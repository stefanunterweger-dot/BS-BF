# -*- coding: utf-8 -*-
"""
Statische Prüfung der erzeugten Flows (ohne Verbindung zu Power Automate):

  * Syntax aller Ausdrücke (@..., @{...}) inkl. Klammern, Zeichenketten und bekannter Funktionen
  * Verweise: body()/outputs()/actions() auf vorhandene Aktionen, items() nur innerhalb der Schleife,
    variables() nur auf initialisierte Variablen, parameters() nur auf definierte Parameter
  * runAfter nur auf Aktionen desselben Bereichs, keine Zyklen
  * Grenzen: 500 Aktionen, Verschachtelung 8, Auswahl höchstens 25 Fälle, Aktionsnamen höchstens 80 Zeichen
  * solution.xml, customizations.xml und Umgebungsvariablen: wohlgeformtes XML, alle Dateien vorhanden

Aufruf: python werkzeuge/pruefen.py [solution/<Name>]
"""

import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

FUNCS = set('''
concat substring slice replace guid toLower toUpper indexOf lastIndexOf startsWith endsWith split trim length
contains empty first last intersection union join skip take createArray chunk sort reverse
if equals less lessOrEquals greater greaterOrEquals and or not
int float string bool array json xml xpath base64 base64ToString base64ToBinary dataUri decodeDataUri uriComponent
uriComponentToString uriHost uriPath uriPathAndQuery uriPort uriQuery uriScheme encodeUriComponent decodeUriComponent binary coalesce isInt isFloat
add sub mul div mod min max range rand
utcNow addDays addHours addMinutes addSeconds addToTime subtractFromTime getFutureTime getPastTime startOfDay startOfHour
startOfMonth dayOfWeek dayOfMonth dayOfYear month year formatDateTime convertFromUtc convertToUtc convertTimeZone ticks
dateDifference parseDateTime formatNumber
parameters variables body outputs actions action trigger triggerBody triggerOutputs triggerFormDataValue
triggerFormDataMultiValues triggerMultipartBody item items iterationIndexes workflow result listCallbackUrl
'''.split())

REF_FUNCS = {'body', 'outputs', 'actions', 'result'}


class ExprError(Exception):
    pass


def tokenize(expr):
    toks, i = [], 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
        elif c == "'":
            j, buf = i + 1, []
            while True:
                if j >= len(expr):
                    raise ExprError('Zeichenkette nicht geschlossen')
                if expr[j] == "'":
                    if j + 1 < len(expr) and expr[j + 1] == "'":
                        buf.append("'")
                        j += 2
                        continue
                    break
                buf.append(expr[j])
                j += 1
            toks.append(('str', ''.join(buf)))
            i = j + 1
        elif c in '(),[]?.':
            toks.append((c, c))
            i += 1
        elif re.match(r'[A-Za-z_]', c):
            m = re.match(r'[A-Za-z_][A-Za-z0-9_]*', expr[i:])
            toks.append(('id', m.group(0)))
            i += m.end()
        elif re.match(r'[-0-9]', c):
            m = re.match(r'-?[0-9]+(\.[0-9]+)?', expr[i:])
            if not m:
                raise ExprError('Ungültiges Zeichen %r' % c)
            toks.append(('num', m.group(0)))
            i += m.end()
        else:
            raise ExprError('Ungültiges Zeichen %r' % c)
    return toks


class Parser:
    def __init__(self, toks):
        self.t, self.i, self.calls = toks, 0, []

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def eat(self, kind):
        k, v = self.peek()
        if k != kind:
            raise ExprError('Erwartet %s, gefunden %s %r' % (kind, k, v))
        self.i += 1
        return v

    def expr(self):
        k, v = self.peek()
        if k == 'str' or k == 'num':
            self.i += 1
        elif k == 'id' and v in ('true', 'false', 'null'):
            self.i += 1
        elif k == 'id':
            self.i += 1
            if v not in FUNCS:
                raise ExprError('Unbekannte Funktion %s' % v)
            self.eat('(')
            args = []
            if self.peek()[0] != ')':
                while True:
                    start = self.i
                    self.expr()
                    args.append(self.t[start:self.i])
                    if self.peek()[0] == ',':
                        self.i += 1
                        continue
                    break
            self.eat(')')
            self.calls.append((v, args))
        else:
            raise ExprError('Unerwartetes Token %s %r' % (k, v))
        # Zugriffe ?['x'] ['x'] .x
        while True:
            k, _ = self.peek()
            if k == '?':
                self.i += 1
                continue
            if k == '[':
                self.i += 1
                self.expr()
                self.eat(']')
                continue
            if k == '.':
                self.i += 1
                self.eat('id')
                continue
            break

    def parse_all(self):
        self.expr()
        if self.i != len(self.t):
            raise ExprError('Überzählige Zeichen ab %r' % (self.t[self.i],))
        return self.calls


def expressions_in(value):
    """Alle Ausdrücke in einem JSON-Zeichenkettenwert."""
    if not isinstance(value, str) or '@' not in value:
        return []
    if value.startswith('@@'):
        return []
    if value.startswith('@') and not value.startswith('@{'):
        return [value[1:]]
    out, i = [], 0
    while True:
        j = value.find('@{', i)
        if j < 0:
            break
        if j > 0 and value[j - 1] == '@':
            i = j + 2
            continue
        # passendes } unter Beachtung von Zeichenketten
        k, depth, instr = j + 2, 1, False
        while k < len(value):
            ch = value[k]
            if instr:
                if ch == "'":
                    if k + 1 < len(value) and value[k + 1] == "'":
                        k += 2
                        continue
                    instr = False
            elif ch == "'":
                instr = True
            elif ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    break
            k += 1
        if depth != 0:
            raise ExprError('@{ ohne schließendes }')
        out.append(value[j + 2:k])
        i = k + 1
    return out


def walk_strings(obj, path=''):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('actions', 'else', 'cases', 'default') and path.endswith('#'):
                continue
            yield from walk_strings(v, path + '/' + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, '%s[%d]' % (path, i))
    elif isinstance(obj, str):
        yield path, obj


def check_flow(path):
    errs, warns = [], []
    d = json.load(open(path, encoding='utf-8'))
    df = d['properties']['definition']
    params = set(df['parameters'])
    all_actions = {}
    variables = set()
    stats = {'count': len(df['triggers']), 'depth': 0}

    def collect(actions, depth, scope_chain, loops):
        stats['depth'] = max(stats['depth'], depth)
        names = set(actions)
        for n, a in actions.items():
            stats['count'] += 1
            if len(n) > 80:
                errs.append('Aktionsname länger als 80 Zeichen: %s' % n)
            if re.search(r'[<>%&\\?/:#*"{}\[\]|@$^~`+=;,]', n.replace('_', '')):
                errs.append('Unzulässiges Zeichen im Aktionsnamen: %s' % n)
            if n in all_actions:
                errs.append('Doppelter Aktionsname: %s' % n)
            if len(a.get('description') or '') > 256:
                errs.append('Notiz von %s länger als 256 Zeichen' % n)
            all_actions[n] = {'action': a, 'loops': list(loops), 'scope': id(actions)}
            for p in a.get('runAfter', {}):
                if p not in names:
                    errs.append('runAfter von %s verweist auf %s außerhalb des Bereichs' % (n, p))
            if a.get('type') == 'InitializeVariable':
                for v in a['inputs']['variables']:
                    variables.add(v['name'])
                if depth > 1:
                    errs.append('Variable in Bereich initialisiert (nur oberste Ebene erlaubt): %s' % n)
            sub_loops = loops + [n] if a.get('type') == 'Foreach' else loops
            if 'actions' in a:
                collect(a['actions'], depth + 1, scope_chain + [n], sub_loops)
            if 'else' in a:
                collect(a['else'].get('actions', {}), depth + 1, scope_chain + [n], sub_loops)
            if a.get('type') == 'Switch':
                if len(a['cases']) > 25:
                    errs.append('Auswahl %s hat %d Fälle (> 25)' % (n, len(a['cases'])))
                vals = [c['case'] for c in a['cases'].values()]
                if len(vals) != len(set(vals)):
                    errs.append('Auswahl %s hat doppelte Fallwerte' % n)
                for c in a['cases'].values():
                    collect(c['actions'], depth + 1, scope_chain + [n], sub_loops)
                collect(a.get('default', {}).get('actions', {}), depth + 1, scope_chain + [n], sub_loops)
        # Zyklen
        graph = {n: list(a.get('runAfter', {})) for n, a in actions.items()}
        seen, stack = set(), set()

        def dfs(x):
            if x in stack:
                errs.append('Zyklus in runAfter bei %s' % x)
                return
            if x in seen:
                return
            stack.add(x)
            for y in graph.get(x, []):
                dfs(y)
            stack.discard(x)
            seen.add(x)
        for x in graph:
            dfs(x)
        starts = [n for n, a in actions.items() if not a.get('runAfter')]
        if actions and len(starts) == 0:
            errs.append('Kein Startpunkt im Bereich')

    collect(df['actions'], 1, [], [])
    if stats['count'] > 500:
        errs.append('%d Aktionen (> 500)' % stats['count'])
    if stats['depth'] > 9:  # Bereichsebene + 8 Verschachtelungen
        errs.append('Verschachtelungstiefe %d' % stats['depth'])

    def check_value(owner, loops, s, where):
        try:
            exprs = expressions_in(s)
        except ExprError as e:
            errs.append('%s %s: %s' % (owner, where, e))
            return
        for ex in exprs:
            if len(ex) > 8192:
                errs.append('%s %s: Ausdruck mit %d Zeichen (Grenze 8.192)' % (owner, where, len(ex)))
            try:
                calls = Parser(tokenize(ex)).parse_all()
            except ExprError as e:
                errs.append('%s %s: %s in »%s«' % (owner, where, e, ex[:160]))
                continue
            for fn, args in calls:
                if not args or args[0][0][0] != 'str' or len(args[0]) != 1:
                    if fn in REF_FUNCS | {'items', 'variables', 'parameters'} and args:
                        warns.append('%s: %s() mit berechnetem Namen' % (owner, fn))
                    continue
                ref = args[0][0][1]
                if fn in REF_FUNCS and ref not in all_actions:
                    errs.append('%s: %s(%r) – Aktion fehlt' % (owner, fn, ref))
                elif fn in REF_FUNCS and not set(all_actions[ref]['loops']) <= set(loops):
                    errs.append('%s: %s(%r) – Aktion liegt in einer Schleife, von außen nicht referenzierbar' % (owner, fn, ref))
                if fn == 'items' and ref not in loops:
                    errs.append('%s: items(%r) außerhalb der Schleife' % (owner, ref))
                if fn == 'variables' and ref not in variables:
                    errs.append('%s: variables(%r) nicht initialisiert' % (owner, ref))
                if fn == 'parameters' and ref not in params:
                    errs.append('%s: parameters(%r) nicht definiert' % (owner, ref))

    for tn, t in df['triggers'].items():
        if len(t.get('description') or '') > 256:
            errs.append('Notiz des Auslösers %s länger als 256 Zeichen' % tn)
        for where, s in walk_strings(t):
            check_value(tn, [], s, where)
    for n, info in all_actions.items():
        a = info['action']
        own = {k: v for k, v in a.items() if k not in ('actions', 'else', 'cases', 'default')}
        if a.get('type') == 'Switch':
            own['expression'] = a['expression']
        for where, s in walk_strings(own):
            check_value(n, info['loops'], s, where)
        if a.get('type') == 'Foreach':
            check_value(n, info['loops'], a['foreach'], 'foreach')
    # Verbindungen
    conns = d['properties']['connectionReferences']
    text = json.dumps(df)
    for cn in re.findall(r'"connectionName": "([^"]+)"', text):
        if cn not in conns:
            errs.append('Verbindung %s nicht in connectionReferences' % cn)
    return errs, warns, stats


def check_solution(sol_dir):
    errs = []
    for f in ['solution.xml', 'customizations.xml', '[Content_Types].xml']:
        try:
            ET.parse(os.path.join(sol_dir, f))
        except Exception as e:  # noqa: BLE001
            errs.append('%s: %s' % (f, e))
    cust = ET.parse(os.path.join(sol_dir, 'customizations.xml')).getroot()
    sol = ET.parse(os.path.join(sol_dir, 'solution.xml')).getroot()
    roots = {rc.get('id').strip('{}').lower() for rc in sol.iter('RootComponent') if rc.get('type') == '29'}
    wfs = cust.find('Workflows')
    ids = set()
    for wf in wfs:
        wid = wf.get('WorkflowId').strip('{}').lower()
        ids.add(wid)
        jf = wf.findtext('JsonFileName').lstrip('/')
        if not os.path.exists(os.path.join(sol_dir, jf)):
            errs.append('Fehlende Flowdatei %s' % jf)
    if ids != roots:
        errs.append('RootComponents passen nicht zu den Workflows')
    ct = open(os.path.join(sol_dir, '[Content_Types].xml'), encoding='utf-8').read()
    for evx in glob.glob(os.path.join(sol_dir, 'environmentvariabledefinitions', '*', 'environmentvariabledefinition.xml')):
        ET.parse(evx)
        schema = os.path.basename(os.path.dirname(evx))
        if '/environmentvariabledefinitions/%s/' % schema not in ct:
            errs.append('Content_Types ohne Eintrag für %s' % schema)
    # Parameter der Flows <-> Umgebungsvariablen
    schemas = {os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(sol_dir, 'environmentvariabledefinitions', '*', '*.xml'))}
    for jf in glob.glob(os.path.join(sol_dir, 'Workflows', '*.json')):
        d = json.load(open(jf, encoding='utf-8'))
        for pn, p in d['properties']['definition']['parameters'].items():
            sn = p.get('metadata', {}).get('schemaName')
            if sn and sn not in schemas:
                errs.append('%s: Parameter %s ohne Umgebungsvariable' % (os.path.basename(jf), sn))
    crs = {c.get('connectionreferencelogicalname') for c in cust.iter('connectionreference')}
    for jf in glob.glob(os.path.join(sol_dir, 'Workflows', '*.json')):
        d = json.load(open(jf, encoding='utf-8'))
        for c in d['properties']['connectionReferences'].values():
            if c['connection']['connectionReferenceLogicalName'] not in crs:
                errs.append('%s: Verbindungsverweis fehlt' % os.path.basename(jf))
    return errs


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sol_dir = sys.argv[1] if len(sys.argv) > 1 else glob.glob(os.path.join(root, 'solution', '*', 'solution.xml'))[0].rsplit(os.sep, 1)[0]
    total_err = 0
    for e in check_solution(sol_dir):
        print('SOLUTION FEHLER:', e)
        total_err += 1
    for jf in sorted(glob.glob(os.path.join(sol_dir, 'Workflows', '*.json'))):
        errs, warns, stats = check_flow(jf)
        name = os.path.basename(jf)
        status = 'OK ' if not errs else 'FEHLER'
        print('%s %4d Aktionen Tiefe %d  %s' % (status, stats['count'], stats['depth'], name))
        for e in errs:
            print('    -', e)
        for w in warns:
            print('    (Hinweis)', w)
        total_err += len(errs)
    print('Fehler gesamt: %d' % total_err)
    sys.exit(1 if total_err else 0)


if __name__ == '__main__':
    main()
