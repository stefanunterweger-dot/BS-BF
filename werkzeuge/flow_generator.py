# -*- coding: utf-8 -*-
"""
Erzeugt aus dem Zwischenmodell (zwischenmodell.py) eine Power-Automate-Flowdefinition
(Cloud-Flow innerhalb einer Solution) nach Microsoft-Empfehlungen:

  * Verbindungsverweise statt fester Verbindungen
  * Umgebungsvariablen statt fest eingetragener Website-, Listen- und Empfängerwerte
  * Auslösebedingungen statt Bedingungen im Flow (weniger Läufe)
  * Fehlerbehandlung mit Versuch/Fehler-Bereichen (Try/Catch) und Benachrichtigung
  * sprechende Aktionsnamen und Notizen mit Herkunft aus Nintex/SharePoint Designer
  * alle Variablen in einer Aktion initialisiert, aufeinanderfolgende Feldänderungen
    zu einem Aktualisierungsaufruf zusammengefasst (ressourcenschonend)
"""

import copy
import re
import xml.etree.ElementTree as ET

from ausdruecke import q, lit, at, interp, connector_key, path_get, xpath_join, safe_action_name
from zwischenmodell import walk, tpl_text, cond_text

SP_API = '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'
OL_API = '/providers/Microsoft.PowerApps/apis/shared_office365'

TEXT_TYPES = {'Text', 'Note', 'URL', 'Calculated', 'Computed', 'File', 'Guid', None, ''}
NUM_TYPES = {'Number', 'Currency', 'Counter', 'Integer'}
BOOL_TYPES = {'Boolean', 'AllDayEvent'}


USER_SELECT_MIN = 5   # ab mehr Einzelpersonen je Mailfeld: Zuordnung per Auswählen-Aktion
DESC_MAX = 256       # Microsoft-Grenze für description


class Unit:
    """Element einer Aktionsfolge: einzelne Aktion oder Parallelgruppe."""

    def __init__(self, name=None, action=None, branches=None):
        self.name = name
        self.action = action
        self.branches = branches


class FlowContext:
    """Alles, was der Generator über Liste, Web und Umgebungsvariablen wissen muss."""

    def __init__(self, **kw):
        self.flow_name = kw['flow_name']
        self.description = kw.get('description', '')
        self.source_type = kw['source_type']            # Nintex / SPD2010
        self.source_name = kw['source_name']
        self.web_path = kw['web_path']                   # z. B. BT/TS
        self.list_title = kw.get('list_title')           # None bei Website-Workflows
        self.list_id = (kw.get('list_id') or '').lower()
        self.is_library = kw.get('is_library', False)
        self.fields = kw.get('fields', {})               # interner Name -> {type, format, display}
        self.other_lists = kw.get('other_lists', {})     # list_id -> {title, fields, param}
        self.p_site = kw['p_site']                       # Parametername (Umgebungsvariable) Web-URL
        self.p_list = kw.get('p_list')                   # Parametername Liste
        self.p_map = kw['p_map']
        self.p_test = kw['p_test']
        self.p_error = kw['p_error']
        self.p_errlog = kw.get('p_errlog')               # Fehlerprotokoll-Liste in der Stamm-Websitesammlung
        self.p_fallback = kw['p_fallback']
        self.p_service = kw['p_service']
        self.p_sitecoll = kw['p_sitecoll']
        self.trigger = kw['trigger']                     # create / change / both / manual / schedule
        self.start_change_condition = kw.get('start_change_condition')
        self.start_create_condition = kw.get('start_create_condition')
        self.variables = kw.get('variables', [])
        self.config = kw['config']
        self.resolve_workflow = kw.get('resolve_workflow')   # Name -> (meta, modell) für "Workflow starten"
        self.old_urls = kw.get('old_urls', [])
        self.schedule = kw.get('schedule')
        self.required_fields = kw.get('required_fields', [])   # [(interner Name, Typ)]
        self.p_view = kw.get('p_view')                         # Ansicht (Spalten begrenzen) bei > 12 Nachschlagespalten


class FlowGenerator:

    def __init__(self, ctx):
        self.ctx = ctx
        self.tz = ctx.config.get('zeitzone', 'W. Europe Standard Time')
        self.names = set()
        self.notes = []            # Hinweise für den Bericht
        self.used_params = set()
        self.var_types = {}
        self.group_actions = {}    # SP-Gruppe -> Aktionsname
        self.success_states = {}   # Aktionsname -> runAfter-Status für Nachfolger
        self.query_vars = {}       # Variable -> Abfrage-Info
        self.loop_stack = []       # [(loop_name, list_id, value_var)]
        self.item_mode = 'trigger'
        self.attach_needed = False
        self.counter = {}
        self.required_filled = set()
        self.used_fields = set()
        self.need_checkin = False
        self.display_shadow = {}   # Personenvariable -> Variable mit Anzeigenamen
        self.cond_stack = []       # umschließende Bedingungen (None = Sonst-Zweig)
        self.refetch_names = []    # Neuabruf-Aktionen (404 = Element gelöscht)

    # ------------------------------------------------------------------ Namen
    def name(self, text):
        base = safe_action_name(text)
        n, i = base, 2
        while n in self.names:
            suffix = '_%d' % i
            n = base[:80 - len(suffix)] + suffix
            i += 1
        self.names.add(n)
        return n

    def param(self, pname):
        self.used_params.add(pname)
        return "parameters(%s)" % q(pname)

    # ------------------------------------------------------------------ Feldzugriff
    def field_info(self, field, list_id=None):
        fields = self.ctx.fields
        if list_id and list_id != self.ctx.list_id and list_id in self.ctx.other_lists:
            fields = self.ctx.other_lists[list_id]['fields']
        info = fields.get(field)
        if info is None:
            low = {k.lower(): v for k, v in fields.items()}
            info = low.get((field or '').lower())
        return info or {'type': None, 'format': None, 'display': field}

    def item_base(self):
        if self.item_mode == 'var':
            return "variables('varElement')"
        if self.item_mode == 'get':
            return "body(%s)" % q(self.get_item_name)
        return "triggerBody()"

    def field_raw(self, field, base=None, list_id=None, purpose='text', ftype_hint=None, coercion=None):
        """Rohausdruck für ein Feld. purpose: text | compare | email | empty | number | bool | obj."""
        own_item = base is None
        if own_item:
            self.used_fields.add(field)
        if own_item and field == 'Editor' and self.item_mode == 'var' and self.ctx.trigger not in ('manual', 'schedule'):
            # Bearbeiter der auslösenden Änderung (wie Nintex), nicht der nach Neuabruf/Aktualisierung
            base = 'triggerBody()'
        base = base or self.item_base()
        info = self.field_info(field, list_id)
        ftype = info['type'] or ftype_hint
        if field == '_CheckinComment' and own_item and self.ctx.is_library:
            self.need_checkin = True
            return "coalesce(body('Eincheckkommentar_abrufen')?['CheckInComment'], '')"
        key = connector_key(field)
        if field in ('ItemUrl',):
            key = '{Link}'
        x = path_get(base, key)
        if purpose == 'empty' or purpose == 'obj':
            if ftype in ('Choice', 'Lookup') and purpose == 'empty':
                return path_get(base, key, 'Value')
            return x
        if purpose == 'email':
            if ftype in ('User', 'UserMulti') and info.get('groups'):
                hint = ('Personenfeld %s erlaubt auch SharePoint-Gruppen: der Connector liefert für Gruppen '
                        'keine E-Mail-Adresse, diese Empfänger entfallen – bei Bedarf Gruppe als Empfänger '
                        'ergänzen oder E-Mail-aktivierte Gruppe verwenden.' % info.get('display', field))
                if hint not in self.notes:
                    self.notes.append(hint)
            if ftype == 'User':
                return path_get(base, key, 'Email')
            if ftype == 'UserMulti':
                return xpath_join(x, 'Email', ';')
            return x
        if ftype in ('Choice', 'Lookup', 'WorkflowStatus'):
            return path_get(base, key, 'Value')
        co = coercion or ''
        prop = 'Email' if 'Email' in co else 'Claims' if 'Login' in co else 'DisplayName'
        if ftype == 'User':
            return path_get(base, key, prop)
        if ftype == 'UserMulti':
            sep = ';' if 'Semicolon' in co else ('; ' if prop != 'DisplayName' else ', ')
            return xpath_join(x, prop, sep)
        if ftype in ('LookupMulti', 'MultiChoice'):
            return xpath_join(x, 'Value', ';' if 'Semicolon' in (coercion or '') else ', ')
        if ftype in BOOL_TYPES:
            if purpose in ('compare', 'bool'):
                return "coalesce(%s, false)" % x
            return "if(equals(%s, true), 'Ja', 'Nein')" % x
        if ftype in NUM_TYPES:
            if purpose in ('compare', 'number'):
                return "float(coalesce(%s, 0))" % x
            return x
        if ftype == 'DateTime':
            if purpose == 'compare':
                return x
            fmt = 'dd.MM.yyyy' if info.get('format') == 'DateOnly' or coercion == 'DateTimeToStringShortDate' \
                else 'dd.MM.yyyy HH:mm'
            lst_fields = self.ctx.fields if not list_id or list_id == self.ctx.list_id else \
                self.ctx.other_lists.get(list_id, {}).get('fields', {})
            if field in ('EventDate', 'EndDate') and 'fAllDayEvent' in lst_fields:
                # Ganztägige Termine speichert SharePoint ohne Zeitzone – nicht umrechnen
                return ("if(empty(%s), '', if(equals(%s, true), formatDateTime(%s, %s), "
                        "formatDateTime(convertFromUtc(%s, %s), %s)))" % (
                            x, path_get(base, 'fAllDayEvent'), x, q(fmt), x, q(self.tz), q(fmt)))
            return "if(empty(%s), '', formatDateTime(convertFromUtc(%s, %s), %s))" % (x, x, q(self.tz), q(fmt))
        return x

    def field_type(self, field, list_id=None, hint=None):
        return self.field_info(field, list_id)['type'] or hint

    # ------------------------------------------------------------------ Werte / Vorlagen
    def common_raw(self, name):
        c = self.ctx
        if name == 'ItemUrl':
            return path_get(self.item_base(), '{Link}')
        if name in ('InitiatorsDisplayName', 'Initiator'):
            if c.trigger == 'manual':
                return "triggerOutputs()?['headers']?['x-ms-user-name']"
            if c.trigger == 'schedule':
                return "'Power Automate'"
            return "triggerBody()?['Editor']?['DisplayName']"
        if name == 'CurrentDate':
            return "formatDateTime(convertFromUtc(utcNow(), %s), 'dd.MM.yyyy')" % q(self.tz)
        if name == 'CurrentTime':
            return "formatDateTime(convertFromUtc(utcNow(), %s), 'HH:mm:ss')" % q(self.tz)
        if name == 'ListName':
            return q(c.list_title or '')
        if name == 'WorkflowTitle':
            return q(c.source_name)
        if name == 'WebUrl':
            return self.param(c.p_site)
        self.notes.append('Platzhalter {Common:%s} nicht abbildbar – leer gelassen.' % name)
        return "''"

    def var_raw(self, name, purpose='text'):
        loop = self.loop_for_var(name)
        if loop:
            return path_get("items(%s)" % q(loop[0]), 'ID')
        if purpose == 'text' and name in self.display_shadow:
            return "variables(%s)" % q(self.display_shadow[name])
        t = self.var_types.get(name, 'Text')
        v = "variables(%s)" % q(name)
        if t == 'ArrayList' and purpose == 'text':
            return "join(%s, ', ')" % v
        if purpose == 'text' and t not in ('Text', 'User'):
            return "string(%s)" % v
        return v

    def loop_for_var(self, var):
        for loop_name, list_id, value_var in reversed(self.loop_stack):
            if value_var == var:
                return (loop_name, list_id)
        return None

    def cross_raw(self, v, purpose='text'):
        """Querverweis auf andere Liste."""
        val = v.get('value') or {}
        # Fall 1: Schleife über Abfrageergebnis, Vergleich über ID mit Schleifenvariable
        if v.get('compare') == 'ID' and val.get('v') == 'var':
            loop = self.loop_for_var(val['name'])
            if loop:
                return self.field_raw(v['field'], base="items(%s)" % q(loop[0]), list_id=loop[1], purpose=purpose,
                                      ftype_hint=v.get('ftype'))
        # Fall 2: Suche Feld = Wert und Rückgabe desselben Felds -> ergibt den Vergleichswert
        if v.get('compare') == v.get('field') and val.get('v') == 'tpl':
            return self.tpl_raw(val)
        self.notes.append('Querverweis auf Liste %s (%s über %s) vereinfacht – bitte prüfen.' % (
            v.get('list_id'), v.get('field'), v.get('compare')))
        return "''"

    def part_raw(self, kind, val, html=False):
        if kind == 'text':
            t = val
            if html:
                t = t.replace('\r\n', '\n').replace('\n', '<br>')
            return q(self.rewrite_urls_literal(t))
        if kind == 'item':
            return self.field_raw(val)
        if kind == 'var':
            return self.var_raw(val)
        return self.common_raw(val)

    def rewrite_urls_literal(self, t):
        return t

    def tpl_value(self, t, html=False, plain=False):
        """Vorlage als JSON-Wert mit @{…}-Einbettungen. plain=True: reiner Text (Betreff), HTML-Entitäten auflösen."""
        if t is None:
            return ''
        if t.get('v') != 'tpl':
            return interp(self.value_raw(t))
        out = []
        for kind, val in t['parts']:
            if kind == 'text':
                txt = val.replace('\r\n', '\n')
                if html:
                    txt = txt.replace('\n', '<br>')
                if plain:
                    txt = decode_entities(txt)
                out.append(self.text_with_urls(txt))
            elif plain and kind == 'var':
                out.append(interp("replace(%s, '&nbsp;', ' ')" % self.part_raw(kind, val)))
            else:
                out.append(interp(self.part_raw(kind, val)))
        s = ''.join(out)
        if s.startswith('@') and not s.startswith('@{') and not s.startswith('@@'):
            s = '@' + s
        return s

    def text_with_urls(self, txt):
        """Literaltext maskieren und alte Site-URLs durch die Umgebungsvariable ersetzen."""
        if not self.ctx.old_urls:
            return txt.replace('@{', '@@{')
        pat = re.compile('|'.join(re.escape(u) for u in sorted(self.ctx.old_urls, key=len, reverse=True)), re.I)
        out, pos = [], 0
        for m in pat.finditer(txt):
            out.append(txt[pos:m.start()].replace('@{', '@@{'))
            out.append(interp(self.param(self.ctx.p_sitecoll)))
            pos = m.end()
        out.append(txt[pos:].replace('@{', '@@{'))
        return ''.join(out)

    def tpl_raw(self, t, html=False):
        """Vorlage als Rohausdruck (concat)."""
        if t is None:
            return "''"
        if t.get('v') != 'tpl':
            return self.value_raw(t)
        parts = [p for p in t['parts'] if not (p[0] == 'text' and p[1] == '')]
        if not parts:
            return "''"
        raws = [self.part_raw(k, v, html) for k, v in parts]
        if len(raws) == 1:
            k = parts[0][0]
            return raws[0] if k == 'text' else "string(%s)" % raws[0] if k == 'var' else raws[0]
        return "concat(%s)" % ', '.join(raws)

    def value_raw(self, v, purpose='text'):
        k = v.get('v')
        if k == 'tpl':
            return self.tpl_raw(v)
        if k == 'field':
            ftype = v.get('ftype')
            coercion = v.get('coercion') or ''
            if purpose == 'email':
                return self.field_raw(v['field'], purpose='email', ftype_hint=ftype)
            if purpose in ('number',):
                return self.field_raw(v['field'], purpose='number', ftype_hint=ftype)
            return self.field_raw(v['field'], purpose='text', ftype_hint=ftype, coercion=coercion)
        if k == 'var':
            return self.var_raw(v['name'], purpose)
        if k == 'cross':
            return self.cross_raw(v, purpose)
        if k == 'bool':
            return 'true' if v['value'] else 'false'
        if k == 'num':
            return str(v['value'])
        return "''"

    # ------------------------------------------------------------------ Empfänger
    def recipient_parts(self, recips, skip_users=False):
        """Liste von (rohausdruck, ist_dynamisch)."""
        out = []
        for r in recips:
            k = r['r']
            if k == 'user' and skip_users:
                continue
            if k == 'email':
                addr = r['address'].strip()
                if '@' in addr:
                    out.append((q(addr + ';'), False))
            elif k == 'user':
                acc = r['account'].lower()
                out.append(("%s?[%s]" % (self.param(self.ctx.p_map), q(acc)), True))
            elif k == 'group':
                act = self.group_action(r['name'])
                out.append((xpath_join("body(%s)?['value']" % q(act), 'Email', ';'), True))
            else:  # Vorlage (Variable, Personenfeld, Text)
                for kind, val in r['parts']:
                    if kind == 'text':
                        for a in re.split(r'[;,]', val):
                            a = a.replace('&nbsp;', '').strip()
                            if '@' in a:
                                out.append((q(a + ';'), False))
                    elif kind == 'item':
                        out.append((self.field_raw(val, purpose='email'), True))
                    elif kind == 'var':
                        out.append((self.var_raw(val, 'email'), True))
                    else:
                        out.append((self.common_raw(val), True))
        return out

    def recipients_raw(self, recips, clean=False, pre=None, label=''):
        users = [r['account'].lower() for r in recips if r['r'] == 'user']
        # Viele Einzelpersonen: einmal je Mail über eine Auswählen-Aktion zuordnen, statt jeden Eintrag
        # einzeln in den Ausdruck zu schreiben (Grenze 8.192 Zeichen je Ausdruck)
        use_select = pre is not None and len(users) > USER_SELECT_MIN
        parts = self.recipient_parts(recips, skip_users=use_select)
        if use_select:
            sel = self.name('Empfänger zuordnen - %s' % label)
            pre.append(Unit(sel, {
                'type': 'Select',
                'inputs': {'from': '@createArray(%s)' % ', '.join(q(a) for a in users),
                           'select': "@coalesce(%s?[item()], '')" % self.param(self.ctx.p_map)},
                'description': 'Konten der Empfänger über bsbf_EmpfaengerZuordnung in Mailadressen umsetzen '
                               '(einmal je Mail, hält die Ausdrücke kurz).'}))
            parts.append(("join(body(%s), ';')" % q(sel), True))
        if not parts:
            return "''"
        raws = []
        dynamic = False
        for raw, dyn in parts:
            if dyn:
                dynamic = True
                # Bereinigt: leere Einträge entfernt die xpath-Bereinigung, der Ausdruck steht nur einmal
                raws.append("concat(coalesce(%s, ''), ';')" % raw if clean else
                            "if(empty(%s), '', concat(%s, ';'))" % (raw, raw))
            else:
                raws.append(raw)
        res = raws[0] if len(raws) == 1 else "concat(%s)" % ', '.join(raws)
        if clean and dynamic:
            # Einträge ohne @ (z. B. nicht aufgelöste Namen) entfernen – sonst lehnt Outlook die ganze Mail ab
            res = ("join(xpath(xml(concat('<r><v>', join(split(replace(replace(%s, '&', '&amp;'), '<', '&lt;'), ';'), "
                   "'</v><v>'), '</v></r>')), '/r/v[contains(., \"@\")]/text()'), ';')" % res)
        return res

    def group_action(self, group):
        if group not in self.group_actions:
            self.group_actions[group] = self.name('SharePoint-Gruppe abrufen - %s' % group)
        return self.group_actions[group]

    # ------------------------------------------------------------------ Bedingungen
    def cond(self, c):
        k = c.get('c')
        if k == 'true' or c is None:
            return {'equals': [True, True]}
        if k == 'and':
            return {'and': [self.cond(c['l']), self.cond(c['r'])]}
        if k == 'or':
            return {'or': [self.cond(c['l']), self.cond(c['r'])]}
        if k != 'cmp':
            self.notes.append('Bedingung nicht abbildbar – als WAHR übernommen: %s' % c)
            return {'equals': [True, True]}
        op = c['op']
        L, R = c['left'], c.get('right') or {'v': 'tpl', 'parts': []}
        ltype = self.operand_type(L)
        if op in ('IsEmpty', 'NotIsEmpty'):
            raw = self.operand_raw(L, 'empty')
            e = {'equals': ['@empty(%s)' % raw, True]}
            return e if op == 'IsEmpty' else {'not': e}
        # Datum gegen aktuelles Datum
        if self.is_current_date(R) or ltype == 'DateTime':
            lraw = self.operand_raw(L, 'compare')
            rraw = "utcNow()" if self.is_current_date(R) else self.operand_raw(R, 'compare')
            lt = "ticks(startOfDay(convertFromUtc(%s, %s)))" % (lraw, q(self.tz))
            rt = "ticks(startOfDay(convertFromUtc(%s, %s)))" % (rraw, q(self.tz))
            fn = {'Equal': 'equals', 'NotEqual': 'equals', 'LessThan': 'less', 'LessThanOrEqual': 'lessOrEquals',
                  'GreaterThan': 'greater', 'GreaterThanOrEqual': 'greaterOrEquals'}.get(op, 'equals')
            e = {fn: ['@' + lt, '@' + rt]}
            if op == 'NotEqual':
                e = {'not': e}
            return {'and': [{'not': {'equals': ['@empty(%s)' % lraw, True]}}, e]}
        if ltype in BOOL_TYPES:
            rv = self.bool_literal(R)
            e = {'equals': ['@' + self.operand_raw(L, 'compare'), rv]}
            return {'not': e} if op == 'NotEqual' else e
        if ltype in NUM_TYPES or ltype == 'Number':
            lraw = self.operand_raw(L, 'number')
            rnum = self.num_literal(R)
            rv = rnum if rnum is not None else '@float(%s)' % self.operand_raw(R, 'number')
            fn = {'Equal': 'equals', 'NotEqual': 'equals', 'LessThan': 'less', 'LessThanOrEqual': 'lessOrEquals',
                  'GreaterThan': 'greater', 'GreaterThanOrEqual': 'greaterOrEquals'}.get(op)
            if fn:
                e = {fn: ['@' + lraw, rv]}
                return {'not': e} if op == 'NotEqual' else e
        lraw = self.operand_raw(L, 'text')
        rval = self.operand_value(R)
        if op in ('Equal', 'NotEqual'):
            e = {'equals': ['@' + lraw, rval]}
            return {'not': e} if op == 'NotEqual' else e
        if op in ('Contains', 'NotContains'):
            e = {'contains': ["@coalesce(%s, '')" % lraw, rval]}
            return {'not': e} if op == 'NotContains' else e
        if op in ('StartsWith', 'NotStartsWith'):
            e = {'startsWith': ["@coalesce(%s, '')" % lraw, rval]}
            return {'not': e} if op == 'NotStartsWith' else e
        if op in ('EndsWith', 'NotEndsWith'):
            e = {'endsWith': ["@coalesce(%s, '')" % lraw, rval]}
            return {'not': e} if op == 'NotEndsWith' else e
        fn = {'LessThan': 'less', 'LessThanOrEqual': 'lessOrEquals', 'GreaterThan': 'greater',
              'GreaterThanOrEqual': 'greaterOrEquals'}.get(op)
        if fn:
            return {fn: ['@' + lraw, rval]}
        self.notes.append('Operator %s nicht abbildbar – als WAHR übernommen.' % op)
        return {'equals': [True, True]}

    def is_current_date(self, v):
        return v and v.get('v') == 'tpl' and len(v['parts']) == 1 and v['parts'][0] == ('common', 'CurrentDate')

    def operand_type(self, v):
        k = v.get('v')
        if k == 'field':
            return self.field_type(v['field'], hint=v.get('ftype'))
        if k == 'cross':
            val = v.get('value') or {}
            if v.get('compare') == 'ID' and val.get('v') == 'var':
                loop = self.loop_for_var(val['name'])
                if loop:
                    return self.field_type(v['field'], loop[1], v.get('ftype'))
            return v.get('ftype') if v.get('ftype') not in ('Choice',) else 'Text'
        if k == 'var':
            t = self.var_types.get(v['name'])
            return {'Number': 'Number', 'Boolean': 'Boolean', 'DateTime': 'DateTime'}.get(t)
        return None

    def operand_raw(self, v, purpose):
        k = v.get('v')
        if k == 'field':
            return self.field_raw(v['field'], purpose=purpose, ftype_hint=v.get('ftype'))
        if k == 'cross':
            return self.cross_raw(v, purpose)
        if k == 'var':
            if purpose == 'number':
                return "float(coalesce(%s, 0))" % self.var_raw(v['name'], 'raw')
            return self.var_raw(v['name'], 'raw' if purpose in ('empty', 'compare') else 'text')
        return self.value_raw(v, purpose)

    def operand_value(self, v):
        """Rechte Seite: Literal oder Ausdruck."""
        if v.get('v') == 'tpl' and all(p[0] == 'text' for p in v['parts']):
            return ''.join(p[1] for p in v['parts'])
        return '@' + self.operand_raw(v, 'text')

    def bool_literal(self, v):
        if v.get('v') == 'bool':
            return v['value']
        s = ''.join(p[1] for p in v.get('parts', []) if p[0] == 'text').strip().lower()
        if s in ('true', 'ja', '1', 'yes', 'wahr'):
            return True
        if s in ('false', 'nein', '0', 'no', 'falsch', ''):
            return False
        return '@' + self.operand_raw(v, 'bool')

    def num_literal(self, v):
        if v.get('v') == 'tpl' and all(p[0] == 'text' for p in v['parts']):
            s = ''.join(p[1] for p in v['parts']).strip().replace(',', '.')
            try:
                return float(s)
            except ValueError:
                return None
        return None

    def cond_label(self, c, depth=0):
        """Kurzer deutscher Text für Aktionsnamen."""
        k = c.get('c')
        if k in ('and', 'or'):
            if depth > 0:
                return '…'
            return '%s %s %s' % (self.cond_label(c['l'], 1), 'und' if k == 'and' else 'oder', self.cond_label(c['r'], 1))
        if k != 'cmp':
            return 'immer'

        def lab(v):
            if v.get('v') == 'field':
                return self.field_info(v['field'])['display'] or v['field']
            if v.get('v') == 'var':
                return v['name']
            if v.get('v') == 'cross':
                return v.get('field') or 'Wert'
            if v.get('v') == 'bool':
                return 'Ja' if v['value'] else 'Nein'
            return tpl_text(v).replace('{', '').replace('}', '')[:30]
        op = c['op']
        L, R = lab(c['left']), lab(c.get('right') or {'v': 'tpl', 'parts': []})
        if c['left'].get('v') == 'field' and self.field_type(c['left']['field']) in BOOL_TYPES:
            R = 'Ja' if self.bool_literal(c.get('right') or {'v': 'bool', 'value': False}) is True else 'Nein'
        return {'Equal': '%s ist %s', 'NotEqual': '%s ist nicht %s', 'IsEmpty': '%s ist leer',
                'NotIsEmpty': '%s ist nicht leer', 'Contains': '%s enthält %s', 'NotContains': '%s enthält nicht %s',
                'LessThan': '%s kleiner %s', 'LessThanOrEqual': '%s bis %s', 'GreaterThan': '%s größer %s',
                'GreaterThanOrEqual': '%s ab %s', 'StartsWith': '%s beginnt mit %s',
                'NotStartsWith': '%s beginnt nicht mit %s'}.get(op, '%s ' + op + ' %s').replace(
            '%s', L, 1).replace('%s', R, 1) if '%s' in {'IsEmpty': '%s ist leer', 'NotIsEmpty': '%s ist nicht leer'}.get(op, '%s%s') else ''

    # ------------------------------------------------------------------ Aktionen
    def sp_action(self, op, params, file_op=None):
        p = {'dataset': '@' + self.param(self.ctx.p_site)}
        p.update(params)
        return {'type': 'OpenApiConnection',
                'inputs': {'host': {'connectionName': 'shared_sharepointonline', 'operationId': op, 'apiId': SP_API},
                           'parameters': p, 'authentication': "@parameters('$authentication')"}}

    def table(self, list_id=None):
        if list_id and list_id != self.ctx.list_id and list_id in self.ctx.other_lists:
            return '@' + self.param(self.ctx.other_lists[list_id]['param'])
        return '@' + self.param(self.ctx.p_list)

    def item_id_raw(self):
        return path_get(self.item_base(), 'ID')

    def emit(self, node):
        """Knoten -> Liste von Units."""
        k = node['k']
        fn = getattr(self, 'emit_' + k, None)
        if fn is None:
            self.notes.append('Nicht abbildbare Aktion: %s' % node.get('type'))
            n = self.name('Hinweis - nicht abbildbare Aktion %s' % node.get('type'))
            return [Unit(n, {'type': 'Compose', 'inputs': 'Nicht automatisch abbildbar: %s (%s)' % (
                node.get('type'), node.get('info')), 'description': 'Bitte manuell nachbauen.'})]
        return fn(node)

    def emit_seq(self, node):
        units = []
        items = self.merge_updates(node['items'])
        for i, n in enumerate(items):
            units.extend(self.emit(n))
            rest = items[i + 1:]
            if (n['k'] == 'delay' and rest and self.item_mode == 'var' and self.ctx.list_title
                    and self.cond_stack and self.cond_stack[-1] is not None):
                # Nach der Wartezeit die umschließende Bedingung am neu gelesenen Stand erneut prüfen:
                # Ein paralleler Lauf kann das Kennzeichen inzwischen zurückgesetzt haben (Doppelversand).
                c = self.cond_stack[-1]
                cn = self.name('Bedingung - nach Wartezeit weiterhin ' + self.cond_label(c))
                act = {'type': 'If', 'expression': self.cond_wrap(self.cond(c)),
                       'actions': self.container_actions(self.emit_seq({'k': 'seq', 'items': rest})),
                       'description': 'Doppelversandschutz: Bedingung nach der Wartezeit am aktuellen Stand erneut '
                                      'prüfen (Original: ' + cond_text(c)[:300] + ').'}
                units.append(Unit(cn, act))
                break
        return units

    def merge_updates(self, items):
        """Aufeinanderfolgende Feldänderungen am aktuellen Element zusammenfassen."""
        out = []
        for n in items:
            if n['k'] == 'setfield':
                n = {'k': 'update', 'this': True, 'list': '', 'fields': [(n['field'], n.get('ftype'), n['value'])]}
            if n['k'] == 'update' and n.get('this') and out and out[-1]['k'] == 'update' and out[-1].get('this'):
                prev = out[-1]
                written = {f for f, _, _ in prev['fields']}
                reads = set()
                for _, _, v in n['fields']:
                    reads |= self.fields_read_value(v)
                if not (written & reads):
                    merged = dict(prev)
                    names = [f for f, _, _ in prev['fields']]
                    fields = list(prev['fields'])
                    for f in n['fields']:
                        if f[0] in names:
                            fields[names.index(f[0])] = f
                        else:
                            fields.append(f)
                    merged['fields'] = fields
                    out[-1] = merged
                    continue
            out.append(n)
        return out

    def fields_read_value(self, v):
        r = set()
        if v is None:
            return r
        if v.get('v') == 'field':
            r.add(v['field'])
        elif v.get('v') == 'tpl':
            for kind, val in v['parts']:
                if kind == 'item':
                    r.add(val)
        return r

    def emit_par(self, node):
        branches = []
        for b in node['branches']:
            u = self.emit(b)
            if u:
                branches.append(u)
        if not branches:
            return []
        if len(branches) == 1:
            return branches[0]
        return [Unit(branches=branches)]

    def container_actions(self, units, preds=None):
        actions = {}
        self.link(units, preds or [], actions)
        return actions

    def emit_if(self, node):
        label = self.cond_label(node['cond'])
        n = self.name('Bedingung - ' + label)
        self.cond_stack.append(node['cond'])
        try:
            then_units = self.emit(node['then'])
        finally:
            self.cond_stack.pop()
        self.cond_stack.append(None)
        try:
            else_units = self.emit(node['else_']) if node.get('else_') else []
        finally:
            self.cond_stack.pop()
        act = {'type': 'If', 'expression': self.cond_wrap(self.cond(node['cond'])),
               'actions': self.container_actions(then_units)}
        if else_units:
            act['else'] = {'actions': self.container_actions(else_units)}
        act['description'] = ('Original: ' + cond_text(node['cond']))[:500]
        return [Unit(n, act)]

    def cond_wrap(self, e):
        if 'and' in e or 'or' in e:
            return e
        return {'and': [e]}

    def emit_switch(self, node):
        on = node['on']
        if on.get('v') == 'var':
            expr = "@variables(%s)" % q(on['name'])
            label = on['name']
        else:
            expr = '@' + self.value_raw(on)
            label = 'Wert'
        n = self.name('Auswahl - ' + label)
        cases = {}
        used = set()
        for val, body in node['cases']:
            cn = safe_action_name('Fall - ' + val)
            i = 2
            while cn in used or cn in self.names:
                cn = safe_action_name('Fall - %s %d' % (val, i))
                i += 1
            used.add(cn)
            self.names.add(cn)
            cases[cn] = {'case': val, 'actions': self.container_actions(self.emit(body))}
        act = {'type': 'Switch', 'expression': expr, 'cases': cases,
               'default': {'actions': self.container_actions(self.emit(node['default'])) if node.get('default') else {}}}
        return [Unit(n, act)]

    def emit_sm(self, node):
        """Nintex-Zustandsautomat: linear -> Abfolge von Bereichen, sonst Schleife mit Auswahl."""
        states = {name.lower(): (name, body) for name, body in node['states']}
        order, cur, seen = [], (node['initial'] or '').lower(), set()
        linear = True
        while cur in states and cur not in seen:
            seen.add(cur)
            name, body = states[cur]
            items = flatten_seq(body)
            sets = [x for x in walk(body) if x['k'] == 'setstate']
            if len(sets) > 1 or (sets and (not items or items[-1]['k'] != 'setstate')):
                linear = False
                break
            order.append((name, {'k': 'seq', 'items': [x for x in items if x['k'] != 'setstate']}))
            cur = (sets[0]['state'] if sets else 'ExitStateMachine').lower()
        if linear and order:
            units = []
            for name, body in order:
                inner = self.emit(body)
                n = self.name('Zustand - ' + name)
                units.append(Unit(n, {'type': 'Scope', 'actions': self.container_actions(inner),
                                      'description': 'Nintex-Zustandsautomat, Zustand "%s" (linear umgesetzt)' % name}))
            return units
        # allgemeiner Fall
        var = 'varZustand_%d' % (len([x for x in self.var_types if x.startswith('varZustand_')]) + 1)
        self.var_types[var] = 'Text'
        self.extra_vars.append({'name': var, 'type': 'string', 'value': ''})
        set_init = self.name('Zustand setzen - Start')
        cases = {}
        self.sm_var = var
        for name, body in node['states']:
            cn = self.name('Zustand - ' + name)
            body_units = [Unit(self.name('Zustand beenden - Standard'), {
                'type': 'SetVariable', 'inputs': {'name': var, 'value': 'exitstatemachine'}})] + self.emit(body)
            cases[cn] = {'case': name.lower(), 'actions': self.container_actions(body_units)}
        sw = self.name('Auswahl - aktueller Zustand')
        until = self.name('Zustandsautomat')
        loop_actions = self.container_actions([Unit(sw, {'type': 'Switch', 'expression': "@toLower(variables(%s))" % q(var),
                                                         'cases': cases, 'default': {'actions': {}}})])
        return [Unit(set_init, {'type': 'SetVariable', 'inputs': {'name': var, 'value': (node['initial'] or '').lower()}}),
                Unit(until, {'type': 'Until', 'expression': "@equals(toLower(variables(%s)), 'exitstatemachine')" % q(var),
                             'limit': {'count': 60, 'timeout': 'PT1H'}, 'actions': loop_actions})]

    def emit_setstate(self, node):
        var = getattr(self, 'sm_var', None)
        if not var:
            return []
        return [Unit(self.name('Nächster Zustand - ' + node['state']),
                     {'type': 'SetVariable', 'inputs': {'name': var, 'value': node['state'].lower()}})]

    def emit_mail(self, node):
        c = self.ctx
        test = self.param(c.p_test)
        pre = []
        who = self.recipient_label(node['to'])
        to = self.recipients_raw(node['to'], clean=True, pre=pre, label='An ' + who)
        cc = self.recipients_raw(node['cc'], clean=True, pre=pre, label='Cc ' + who)
        bcc = self.recipients_raw(node['bcc'], clean=True, pre=pre, label='Bcc ' + who)
        fallback = self.param(c.p_fallback)
        to_final = "if(empty(%s), if(empty(%s), %s, %s), %s)" % (test, to, fallback, to, test)
        params = {'emailMessage/To': '@' + to_final}
        if node['cc']:
            params['emailMessage/Cc'] = "@if(empty(%s), %s, '')" % (test, cc)
        if node['bcc']:
            params['emailMessage/Bcc'] = "@if(empty(%s), %s, '')" % (test, bcc)
        subj = self.tpl_value(node['subject'], plain=True)
        params['emailMessage/Subject'] = interp("if(empty(%s), '', '[TEST] ')" % test) + subj.lstrip('@') if subj.startswith('@') and not subj.startswith('@{') else interp("if(empty(%s), '', '[TEST] ')" % test) + subj
        banner = ("if(empty(%s), '', concat('<p style=\"background:#fff3cd;padding:6px;border:1px solid #e0c36c\">"
                  "TESTMODUS – Empfänger im Echtbetrieb: An: ', %s, ' | Cc: ', %s, '</p>'))" % (test, to, cc))
        body = self.tpl_value(node['body'], html=not node.get('html', True))
        if body.startswith('@') and not body.startswith('@{'):
            body = body[1:] if body.startswith('@@') else body
        params['emailMessage/Body'] = interp(banner) + body
        imp = node.get('importance') or 'Normal'
        params['emailMessage/Importance'] = imp if imp in ('Low', 'Normal', 'High') else 'Normal'
        if node.get('attach') and not c.is_library:
            self.attach_needed = True
            params['emailMessage/Attachments'] = "@variables('varAnhaenge')"
        n = self.name('E-Mail senden - an ' + who)
        orig = 'Original-Empfänger: An=%s; Cc=%s' % (
            ', '.join(self.recip_short(r) for r in node['to']) or '-', ', '.join(self.recip_short(r) for r in node['cc']) or '-')
        if node.get('from'):
            orig += '; Absender war: %s (jetzt: Konto der Outlook-Verbindung)' % ', '.join(self.recip_short(r) for r in node['from'])
        act = {'type': 'OpenApiConnection',
               'inputs': {'host': {'connectionName': 'shared_office365', 'operationId': 'SendEmailV2', 'apiId': OL_API},
                          'parameters': params, 'authentication': "@parameters('$authentication')"},
               'description': orig}
        return pre + [Unit(n, act)]

    def recip_short(self, r):
        k = r['r']
        if k == 'user':
            return r['account']
        if k == 'email':
            return r['address']
        if k == 'group':
            return 'SP-Gruppe ' + r['name']
        labels = []
        for kind, val in r['parts']:
            if kind == 'var':
                labels.append(val)
            elif kind == 'item':
                labels.append(self.field_info(val).get('display') or val)
            elif kind == 'text':
                labels.extend(a.strip() for a in re.split(r'[;,]', val) if '@' in a)
            else:
                labels.append(val)
        return ', '.join(labels) or 'Empfänger'

    def recipient_label(self, recips):
        if not recips:
            return 'Ersatzempfänger'
        first = self.recip_short(recips[0])
        first = first.split('\\')[-1]
        first = first.replace('Var:', '').replace('Feld:', '')
        more = ' +%d' % (len(recips) - 1) if len(recips) > 1 else ''
        return first + more

    def update_params(self, fields, list_id=None):
        params = {}
        labels = []
        for fname, ftype_hint, val in fields:
            info = self.field_info(fname, list_id)
            ftype = info['type'] or ftype_hint
            key = 'item/' + connector_key(fname)
            labels.append(info.get('display') or fname)
            if ftype in ('Choice',):
                params[key + '/Value'] = self.set_value(val, 'text')
            elif ftype in NUM_TYPES:
                params[key] = self.set_value(val, 'number')
            elif ftype in BOOL_TYPES:
                params[key] = self.set_value(val, 'bool')
            elif ftype == 'User':
                params[key + '/Claims'] = interp("concat('i:0#.f|membership|', %s)" % self.value_raw(val, 'email'))
            elif ftype == 'Lookup':
                params[key + '/Id'] = self.set_value(val, 'number')
                self.notes.append('Nachschlagefeld %s wird über die ID gesetzt – bitte prüfen.' % fname)
            else:
                params[key] = self.set_value(val, 'text')
        return params, labels

    def fill_required(self, params, written):
        """Pflichtfelder der Liste mit dem aktuellen Wert übergeben (der Connector verlangt sie bei „Element aktualisieren“)."""
        base = self.item_base()
        for fname, ftype in self.ctx.required_fields:
            if fname in written:
                continue
            key = 'item/' + connector_key(fname)
            if any(k == key or k.startswith(key + '/') for k in params):
                continue
            x = path_get(base, connector_key(fname))
            if ftype == 'Choice':
                params[key + '/Value'] = '@' + path_get(base, connector_key(fname), 'Value')
            elif ftype == 'Lookup':
                params[key + '/Id'] = '@' + path_get(base, connector_key(fname), 'Id')
            elif ftype == 'User':
                params[key + '/Claims'] = '@' + path_get(base, connector_key(fname), 'Claims')
            elif ftype in ('UserMulti', 'LookupMulti', 'MultiChoice'):
                params[key] = '@' + x
            else:
                params[key] = '@' + x
            self.required_filled.add(fname)

    def set_value(self, v, purpose):
        if purpose == 'number':
            n = self.num_literal(v) if v.get('v') == 'tpl' else None
            if n is not None:
                return int(n) if n == int(n) else n
            raw = self.value_raw(v, 'number')
            return '@' + (raw if raw.startswith('float(') else 'float(%s)' % raw)
        if purpose == 'bool':
            b = self.bool_literal(v) if v.get('v') in ('tpl', 'bool') else None
            if isinstance(b, bool):
                return b
            return '@' + self.value_raw(v, 'bool')
        if v.get('v') == 'tpl':
            return self.tpl_value(v).replace('&nbsp;', ' ')
        return '@' + self.value_raw(v, 'text')

    def emit_update(self, node):
        if not node.get('this'):
            self.notes.append('Aktualisierung eines Elements in anderer Liste (%s) nicht automatisch abbildbar.' % node.get('list'))
            n = self.name('Hinweis - Element in anderer Liste aktualisieren')
            return [Unit(n, {'type': 'Compose', 'inputs': 'Manuell nachbauen: Update in Liste %s' % node.get('list')})]
        params, labels = self.update_params(node['fields'])
        self.fill_required(params, {f for f, _, _ in node['fields']})
        params['table'] = self.table()
        params['id'] = '@' + self.item_id_raw()
        if self.ctx.p_view:
            params['view'] = '@' + self.param(self.ctx.p_view)
        op = 'PatchFileItem' if self.ctx.is_library else 'PatchItem'
        n = self.name(('Datei-Eigenschaften aktualisieren - ' if self.ctx.is_library else 'Element aktualisieren - ') + ', '.join(labels))
        act = self.sp_action(op, params)
        act['description'] = 'Felder: ' + ', '.join(f for f, _, _ in node['fields'])
        units = [Unit(n, act)]
        if self.item_mode == 'var':
            units.append(Unit(self.name('Elementdaten nachführen - ' + ', '.join(labels)),
                              {'type': 'SetVariable', 'inputs': {'name': 'varElement', 'value': "@body(%s)" % q(n)}}))
        return units

    def emit_setfield(self, node):
        return self.emit_update({'k': 'update', 'this': True, 'list': '', 'fields': [(node['field'], node.get('ftype'), node['value'])]})

    def emit_setvar(self, node):
        var = node['var']
        vt = self.var_types.get(var, node.get('vtype') or 'Text')
        v = node['value']
        if vt == 'Number':
            val = self.set_value(v, 'number')
        elif vt == 'User' or var in self.recipient_vars:
            if v.get('v') == 'field' and self.field_type(v['field'], hint=v.get('ftype')) in ('User', 'UserMulti'):
                val = '@' + self.value_raw(v, 'email')
                val = '@{' + val[1:] + '}'   # null -> '' (SetVariable mit null scheitert)
                if 'DisplayName' in (v.get('coercion') or ''):
                    # Nintex: Variable hält den Anzeigenamen (Text) und dient zugleich als Empfänger.
                    # Im Flow: Variable = Mailadresse (Empfänger), Schattenvariable = Anzeigename (Texte).
                    shadow = self.display_shadow.get(var)
                    if not shadow:
                        shadow = var + '_Anzeigename'
                        self.display_shadow[var] = shadow
                        self.extra_vars.append({'name': shadow, 'type': 'string', 'value': ''})
                    disp = '@{' + self.value_raw(v, 'text') + '}'
                    n = self.name('Variable setzen - ' + var)
                    n2 = self.name('Variable setzen - ' + shadow)
                    return [Unit(n, {'type': 'SetVariable', 'inputs': {'name': var, 'value': val}}),
                            Unit(n2, {'type': 'SetVariable', 'inputs': {'name': shadow, 'value': disp}})]
            elif v.get('v') == 'cross':
                val = '@' + self.cross_raw(v, 'email')
            else:
                val = self.tpl_value(v) if v.get('v') == 'tpl' else '@' + self.value_raw(v, 'text')
                val = self.clean_address_literal(val, var)
        elif vt == 'ArrayList':
            val = '@createArray()'
        else:
            val = self.tpl_value(v) if v.get('v') == 'tpl' else '@' + self.value_raw(v, 'text')
            if isinstance(val, str) and looks_like_address_list(val):
                val = self.clean_address_literal(val, var)
            if isinstance(val, str) and val.startswith('@') and not val.startswith('@{') and not val.startswith('@@'):
                if v.get('v') != 'tpl':
                    val = '@string(%s)' % val[1:] if v.get('v') == 'var' and self.var_types.get(v['name']) not in ('Text', 'User') else val
        if (vt not in ('Number', 'ArrayList', 'Boolean', 'Integer') and isinstance(val, str) and val.startswith('@')
                and not val.startswith('@{') and not val.startswith('@@')):
            # Text-Variable: Interpolation liefert bei leerem Feld '' statt null (null wäre ein Laufzeitfehler)
            val = '@{' + val[1:] + '}'
        n = self.name('Variable setzen - ' + var)
        return [Unit(n, {'type': 'SetVariable', 'inputs': {'name': var, 'value': val}})]

    def clean_address_literal(self, val, var):
        """Ungültige Teile (ohne @) aus fest eingetragenen Adresslisten entfernen."""
        if not isinstance(val, str) or '@{' in val or val.startswith('@'):
            return val
        parts = [p.replace('&nbsp;', '').strip() for p in re.split(r'[;,\n]', val)]
        good = [p for p in parts if '@' in p]
        bad = [p for p in parts if p and '@' not in p]
        if bad:
            self.notes.append('Variable %s: ungültige Adressteile entfernt: %s' % (var, ', '.join(bad)))
        return ';'.join(good)

    def emit_log(self, node):
        if not self.ctx.config.get('protokollAlsCompose'):
            return []
        n = self.name('Protokoll - ' + tpl_text(node['msg'])[:50])
        return [Unit(n, {'type': 'Compose', 'inputs': self.tpl_value(node['msg'])})]

    def emit_delay(self, node):
        m = node['minutes']
        n = self.name('Verzögerung - %d Minuten' % m)
        units = [Unit(n, {'type': 'Wait', 'inputs': {'interval': {'count': m, 'unit': 'Minute'}}})]
        if self.item_mode == 'var' and self.ctx.list_title:
            g = self.name('Element nach Wartezeit neu abrufen')
            params = {'table': self.table(), 'id': '@' + self.item_id_raw()}
            if self.ctx.p_view:
                params['view'] = '@' + self.param(self.ctx.p_view)
            act = self.sp_action('GetFileItem' if self.ctx.is_library else 'GetItem', params)
            act['description'] = 'Wie in Nintex: nach der Wartezeit mit dem aktuellen Stand des Elements weiterarbeiten.'
            self.refetch_names.append(g)
            units.append(Unit(g, act))
            units.append(Unit(self.name('Elementdaten nachführen - nach Wartezeit'),
                              {'type': 'SetVariable', 'inputs': {'name': 'varElement', 'value': "@body(%s)" % q(g)}}))
        return units

    def emit_terminate(self, node):
        n = self.name('Beenden - Workflow abgeschlossen')
        return [Unit(n, {'type': 'Terminate', 'inputs': {'runStatus': 'Succeeded'},
                         'description': ('Ursprüngliche Meldung: ' + tpl_text(node.get('msg')))[:500]})]

    def emit_query(self, node):
        lid = node['list_id']
        title = node['list_title']
        info = self.ctx.other_lists.get(lid) or ({'title': title, 'fields': self.ctx.fields} if lid == self.ctx.list_id else None)
        flt = caml_to_odata(node['where'], self, lid)
        n = self.name('Elemente abrufen - ' + title)
        params = {'table': self.table(lid)}
        if flt:
            params['$filter'] = flt
        act = self.sp_action('GetItems', params)
        act['runtimeConfiguration'] = {'paginationPolicy': {'minimumItemCount': 5000}}
        act['description'] = 'Nintex-Listenabfrage (CAML): ' + node['caml'][:900]
        self.query_vars[node['out']] = {'action': n, 'list_id': lid, 'view_fields': node.get('view_fields') or []}
        return [Unit(n, act)]

    def emit_collection(self, node):
        qv = self.query_vars.get(node['target'])
        if node['op'] == 'Join' and qv and len(qv['view_fields']) == 1:
            f = qv['view_fields'][0]
            sel = self.name('Auswählen - %s aus %s' % (f, node['target']))
            units = [Unit(sel, {'type': 'Select', 'inputs': {
                'from': "@body(%s)?['value']" % q(qv['action']),
                'select': "@item()?[%s]" % q(connector_key(f))}})]
            units.append(Unit(self.name('Variable setzen - ' + node['out']), {
                'type': 'SetVariable', 'inputs': {'name': node['out'],
                                                  'value': "@join(body(%s), %s)" % (q(sel), q(node.get('delim') or ';'))}}))
            return units
        self.notes.append('Sammlungsoperation %s nicht automatisch abbildbar.' % node['op'])
        return []

    def emit_foreach(self, node):
        qv = self.query_vars.get(node['target'])
        n = self.name('Für jedes Element - ' + node['target'])
        if qv:
            self.loop_stack.append((n, qv['list_id'], node['value']))
            body = self.emit(node['body'])
            self.loop_stack.pop()
            act = {'type': 'Foreach', 'foreach': "@body(%s)?['value']" % q(qv['action']),
                   'actions': self.container_actions(body),
                   'runtimeConfiguration': {'concurrency': {'repetitions': 1}}}
            return [Unit(n, act)]
        body = self.emit(node['body'])
        return [Unit(n, {'type': 'Foreach', 'foreach': "@variables(%s)" % q(node['target']),
                         'actions': self.container_actions(body),
                         'runtimeConfiguration': {'concurrency': {'repetitions': 1}}})]

    def emit_startwf(self, node):
        res = self.ctx.resolve_workflow(node['name']) if self.ctx.resolve_workflow else None
        if res is None:
            self.notes.append('Workflow starten (%s): Ziel nicht gefunden – bitte manuell abbilden.' % node['name'])
            return []
        meta, model = res
        inner = self.emit(model)
        n = self.name('Workflow-Logik übernommen - ' + node['name'])
        self.notes.append('„Workflow starten %s“ wurde als eigener Bereich eingebettet (statt Unterflow).' % node['name'])
        return [Unit(n, {'type': 'Scope', 'actions': self.container_actions(inner),
                         'description': 'Ersetzt Nintex-Aktion „Workflow starten“ (%s, warten=%s).' % (node['name'], node.get('wait'))})]

    # ------------------------------------------------------------------ Verknüpfen
    def link(self, units, preds, actions):
        for u in units:
            if u.branches is not None:
                tails = []
                for b in u.branches:
                    t = self.link(b, preds, actions)
                    tails.extend(x for x in t if x not in tails)
                preds = tails
            else:
                u.action['runAfter'] = {p: self.success_states.get(p, ['Succeeded']) for p in preds}
                actions[u.name] = u.action
                preds = [u.name]
        return preds

    # ------------------------------------------------------------------ Auslöser
    def trigger_def(self):
        c = self.ctx
        interval = int(c.config.get('triggerIntervallMinuten', 1))
        if c.trigger == 'schedule':
            sch = c.schedule or {}
            n = safe_action_name('Wiederholung - ' + sch.get('label', 'täglich'))
            rec = {'frequency': sch.get('frequency', 'Week'), 'interval': 1, 'timeZone': self.tz,
                   'schedule': sch.get('schedule', {'weekDays': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
                                                    'hours': ['7'], 'minutes': [0]})}
            return n, {'type': 'Recurrence', 'recurrence': rec,
                       'description': 'Ersetzt den Zeitplan des Nintex-Website-Workflows (bitte Zeitplan prüfen).'}
        if c.trigger == 'manual':
            n = 'Manuell_auslösen_-_Element-ID'
            return n, {'type': 'Request', 'kind': 'Button', 'inputs': {'schema': {
                'type': 'object', 'properties': {'number': {
                    'title': 'Element-ID', 'type': 'number', 'x-ms-dynamically-added': True,
                    'description': 'ID des SharePoint-Elements, für das der Flow laufen soll',
                    'x-ms-content-hint': 'NUMBER'}}, 'required': ['number']}},
                'description': 'Ursprünglich nur manueller Start in SharePoint 2016.'}
        if c.is_library:
            op = 'GetOnNewFileItems' if c.trigger == 'create' else 'GetOnUpdatedFileItems'
            n = 'Wenn_eine_Datei_erstellt_wird_(nur_Eigenschaften)' if c.trigger == 'create' else \
                'Wenn_eine_Datei_erstellt_oder_geändert_wird_(nur_Eigenschaften)'
            params = {'dataset': '@' + self.param(c.p_site), 'table': '@' + self.param(c.p_list)}
        else:
            op = 'GetOnNewItems' if c.trigger == 'create' else 'GetOnUpdatedItems'
            n = 'Wenn_ein_Element_erstellt_wird' if c.trigger == 'create' else 'Wenn_ein_Element_erstellt_oder_geändert_wird'
            params = {'dataset': '@' + self.param(c.p_site), 'table': '@' + self.param(c.p_list)}
        if c.p_view:
            params['view'] = '@' + self.param(c.p_view)
        trig = {'recurrence': {'interval': interval, 'frequency': 'Minute'},
                'splitOn': "@triggerOutputs()?['body/value']",
                'type': 'OpenApiConnection',
                'inputs': {'host': {'connectionName': 'shared_sharepointonline', 'operationId': op, 'apiId': SP_API},
                           'parameters': params, 'authentication': "@parameters('$authentication')"}}
        conds, desc = self.trigger_conditions()
        if conds:
            trig['conditions'] = [{'expression': e} for e in conds]
        if desc:
            trig['description'] = desc[:1000]
        if self.override.get('parallelitaet'):
            trig['runtimeConfiguration'] = {'concurrency': {'runs': int(self.override['parallelitaet'])}}
        return n, trig

    @property
    def override(self):
        ov = dict((self.ctx.config.get('ausloeserAnpassungen') or {}).get(self.ctx.flow_name) or {})
        if getattr(self, 'auto_guard', False) and self.ctx.config.get('doppelversandSchutz', True):
            ov.setdefault('neuAbrufen', True)
        return ov

    def trigger_conditions(self):
        """Auslösebedingungen (laufen nur, wenn wirklich nötig)."""
        c = self.ctx
        base = "triggerBody()"
        conds, desc = [], []
        is_new = "equals(triggerBody()?['Created'], triggerBody()?['Modified'])"
        ov = self.override
        if ov.get('begruendung'):
            desc.append('Angepasster Start: ' + ov['begruendung'])
        for b in ov.get('bedingungen', []):
            conds.append(b['ausdruck'])
            desc.append('Bedingung: ' + b.get('text', b['ausdruck']) + '.')
        if c.trigger in ('change', 'both') and ov.get('schleifenschutz', True):
            svc = self.param(c.p_service)
            conds.append("@not(equals(toLower(coalesce(triggerBody()?['Editor']?['Email'], '')), toLower(coalesce(%s, '-'))))" % svc)
            desc.append('Änderungen durch das Dienstkonto der Flows lösen nicht erneut aus (Schleifenschutz).')
        saved = self.item_mode
        self.item_mode = 'trigger'
        try:
            if c.trigger == 'change' and ov.get('nurAenderung', True):
                conds.append('@not(%s)' % is_new)
                desc.append('Nur bei Änderung (nicht bei Neuanlage), wie in SharePoint 2016.')
                if c.start_change_condition:
                    conds.append('@' + self.cond_expr(c.start_change_condition))
                    desc.append('Bedingter Start (Nintex): ' + cond_text(c.start_change_condition))
            elif c.trigger == 'both':
                parts = []
                if c.start_change_condition:
                    parts.append("or(%s, %s)" % (is_new, self.cond_expr(c.start_change_condition)))
                    desc.append('Bedingter Start bei Änderung (Nintex): ' + cond_text(c.start_change_condition))
                if c.start_create_condition:
                    parts.append("or(not(%s), %s)" % (is_new, self.cond_expr(c.start_create_condition)))
                    desc.append('Bedingter Start bei Neuanlage (Nintex): ' + cond_text(c.start_create_condition))
                conds.extend('@' + p for p in parts)
            elif c.trigger == 'create' and c.start_create_condition:
                conds.append('@' + self.cond_expr(c.start_create_condition))
                desc.append('Bedingter Start (Nintex): ' + cond_text(c.start_create_condition))
        finally:
            self.item_mode = saved
        return conds, ' '.join(desc)

    def cond_expr(self, c):
        """Bedingung als einzelner Rohausdruck (für Auslösebedingungen)."""
        return obj_to_expr(self.cond(c))

    # ------------------------------------------------------------------ Gesamtaufbau
    def build(self, model):
        c = self.ctx
        self.extra_vars = []
        # Doppelversandschutz: Änderungs-Flow, der Mails sendet und das Element selbst aktualisiert
        # (Sperrkennzeichen-Muster). SharePoint 2016 startete keine zweite Instanz, solange eine lief.
        kinds = [n['k'] for n in walk(model)]
        self.auto_guard = (c.trigger in ('change', 'both') and 'mail' in kinds and
                           any(n['k'] == 'setfield' or (n['k'] == 'update' and n.get('this')) for n in walk(model)))
        # Variablentypen
        for v in c.variables:
            self.var_types[v['name']] = v['type']
        for n in walk(model):
            if n['k'] == 'setvar' and n['var'] not in self.var_types:
                self.var_types[n['var']] = n.get('vtype') or 'Text'
        self.recipient_vars = set()
        for n in walk(model):
            if n['k'] == 'mail':
                for r in n['to'] + n['cc'] + n['bcc']:
                    if r['r'] == 'tpl':
                        for kind, val in r['parts']:
                            if kind == 'var':
                                self.recipient_vars.add(val)
        # Elementdaten nachführen, wenn geschriebene Felder später gelesen werden
        written, read = set(), set()
        for n in walk(model):
            if n['k'] in ('setfield',):
                written.add(n['field'])
            if n['k'] == 'update' and n.get('this'):
                written |= {f for f, _, _ in n['fields']}
        read = fields_read_model(model)
        n_updates = sum(1 for n in walk(model) if n['k'] == 'setfield' or (n['k'] == 'update' and n.get('this')))
        if c.trigger in ('manual', 'schedule'):
            self.item_mode = 'get' if c.trigger == 'manual' else 'none'
        has_delay = any(n['k'] == 'delay' for n in walk(model))
        if (written & read or (n_updates > 1 and c.required_fields) or (has_delay and (written or read))) \
                and c.trigger != 'schedule':
            self.item_mode = 'var'
            if written & read:
                self.notes.append('Felder werden im Ablauf geschrieben und danach wieder gelesen (%s) – '
                                  'Elementdaten werden in der Variable varElement nachgeführt.' % ', '.join(sorted(written & read)))

        trig_name, trig = self.trigger_def()
        self.names.add(trig_name)

        pre_units = []
        if c.trigger == 'manual':
            self.get_item_name = self.name('Element abrufen')
            pre_units.append(Unit(self.get_item_name, self.sp_action(
                'GetFileItem' if c.is_library else 'GetItem',
                dict({'table': '@' + self.param(c.p_list), 'id': "@triggerBody()['number']"},
                     **({'view': '@' + self.param(c.p_view)} if c.p_view else {})))))
            if self.item_mode == 'var':
                pass

        main_units = self.emit(model)

        # Variablen initialisieren
        init_vars = []
        type_map = {'Text': ('string', ''), 'User': ('string', ''), 'Number': ('float', 0), 'ArrayList': ('array', []),
                    'Boolean': ('boolean', False), 'DateTime': ('string', ''), 'Integer': ('integer', 0)}
        declared = {}
        for v in c.variables:
            declared[v['name']] = v
        for name, t in self.var_types.items():
            if name.startswith('varZustand_'):
                continue
            vt, default = type_map.get(t, ('string', ''))
            dv = declared.get(name, {}).get('default') or default
            if vt == 'float':
                try:
                    dv = float(str(dv).replace(',', '.'))
                except ValueError:
                    dv = 0
            if vt == 'array':
                dv = []
            init_vars.append({'name': name, 'type': vt, 'value': dv})
        init_vars.extend(self.extra_vars)
        if self.item_mode == 'var':
            src = "@triggerBody()" if c.trigger != 'manual' else "@body(%s)" % q(self.get_item_name)
            init_vars.insert(0, {'name': 'varElement', 'type': 'object', 'value': src})
        if self.attach_needed:
            init_vars.append({'name': 'varAnhaenge', 'type': 'array', 'value': []})

        try_units = list(pre_units) if self.item_mode != 'var' else []
        if self.override.get('neuAbrufen') and self.item_mode == 'var' and c.list_title:
            g = self.name('Element aktuell abrufen')
            params = {'table': self.table(), 'id': '@' + self.item_id_raw()}
            if c.p_view:
                params['view'] = '@' + self.param(c.p_view)
            act = self.sp_action('GetFileItem' if c.is_library else 'GetItem', params)
            act['description'] = ('Aktuellen Stand lesen (Doppelversandschutz): Ein Folgelauf sieht so die Kennzeichen, '
                                  'die ein vorheriger Lauf gesetzt hat, und sendet nicht erneut.')
            self.refetch_names.insert(0, g)
            try_units.append(Unit(g, act))
            try_units.append(Unit(self.name('Elementdaten nachführen - aktueller Stand'),
                                  {'type': 'SetVariable', 'inputs': {'name': 'varElement', 'value': "@body(%s)" % q(g)}}))
        # SharePoint-Gruppen einmal je Lauf auflösen
        for group, an in self.group_actions.items():
            act = self.sp_action('HttpRequest', {
                'parameters/method': 'GET',
                'parameters/uri': "_api/web/sitegroups/getbyname('%s')/users?$select=Email" % group.replace("'", "''"),
                'parameters/headers': {'Accept': 'application/json;odata=nometadata'}})
            act['description'] = ('Ersetzt den Empfänger "SharePoint-Gruppe %s" aus SharePoint 2016. '
                                  'Fehlt die Gruppe, läuft der Flow ohne diese Empfänger weiter.' % group)
            self.success_states[an] = ['Succeeded', 'Failed']
            try_units.append(Unit(an, act))
        if self.attach_needed:
            try_units.extend(self.attachment_units())
        if self.need_checkin:
            lst = self.param(c.p_list)
            uri = ("_api/web/@{if(equals(length(%s), 36), concat('lists(guid''', %s, ''')'), "
                   "concat('lists/getbytitle(''', replace(%s, '''', ''''''), ''')'))}/items(@{%s})/File?$select=CheckInComment"
                   % (lst, lst, lst, self.item_id_raw()))
            act = self.sp_action('HttpRequest', {'parameters/method': 'GET', 'parameters/uri': uri,
                                                 'parameters/headers': {'Accept': 'application/json;odata=nometadata'}})
            act['description'] = ('Eincheck-Kommentar der Datei (liefert der Datei-Auslöser nicht). '
                                  'Bei Ordnern schlägt die Anfrage fehl, der Flow läuft ohne Kommentar weiter.')
            self.names.add('Eincheckkommentar_abrufen')
            self.success_states['Eincheckkommentar_abrufen'] = ['Succeeded', 'Failed']
            try_units.append(Unit('Eincheckkommentar_abrufen', act))
        try_units.extend(main_units)

        actions = {}
        top = []
        if c.trigger == 'manual' and self.item_mode == 'var':
            top.extend(pre_units)
        init_name = 'Variablen_initialisieren'
        self.names.add(init_name)
        if init_vars:
            top.append(Unit(init_name, {'type': 'InitializeVariable', 'inputs': {'variables': init_vars},
                                        'description': 'Alle Workflow-Variablen aus Nintex/SharePoint Designer.'}))
        try_name = 'Versuch_-_Hauptablauf'
        catch_name = 'Fehler_-_Behandlung'
        self.names.update([try_name, catch_name])
        try_actions = self.container_actions(try_units)
        top.append(Unit(try_name, {'type': 'Scope', 'actions': try_actions,
                                   'description': 'Fachlicher Ablauf, umgesetzt aus %s-Workflow „%s“.' % (c.source_type, c.source_name)}))
        self.link(top, [], actions)
        actions[catch_name] = self.catch_scope(try_name, try_actions)
        params = self.parameters_block()
        definition = {
            '$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
            'contentVersion': '1.0.0.0',
            'parameters': params,
            'triggers': {trig_name: trig},
            'actions': actions,
            'outputs': {}}
        return definition

    def attachment_units(self):
        c = self.ctx
        get_att = self.name('Anhänge abrufen')
        loop = self.name('Für jeden Anhang')
        content = self.name('Anhanginhalt abrufen')
        append = self.name('Anhang zur Liste hinzufügen')
        item_id = '@' + self.item_id_raw()
        inner = [Unit(content, self.sp_action('GetAttachmentContent', {
            'table': '@' + self.param(c.p_list), 'itemId': item_id, 'attachmentId': "@items(%s)?['Id']" % q(loop)})),
            Unit(append, {'type': 'AppendToArrayVariable', 'inputs': {'name': 'varAnhaenge', 'value': {
                'Name': "@items(%s)?['DisplayName']" % q(loop), 'ContentBytes': "@body(%s)" % q(content)}}})]
        loop_act = {'type': 'Foreach', 'foreach': "@body(%s)" % q(get_att), 'actions': self.container_actions(inner),
                    'runtimeConfiguration': {'concurrency': {'repetitions': 1}}}
        cond_name = self.name('Bedingung - Element hat Anhänge')
        inner_units = [Unit(get_att, self.sp_action('GetItemAttachments', {
            'table': '@' + self.param(c.p_list), 'itemId': item_id})), Unit(loop, loop_act)]
        self.used_fields.add('Attachments')
        act = {'type': 'If', 'expression': {'and': [{'equals': ['@' + path_get(self.item_base(), 'Attachments'), True]}]},
               'actions': self.container_actions(inner_units),
               'description': 'Nintex-Option „Anhänge des Elements mitsenden“.'}
        return [Unit(cond_name, act)]

    @staticmethod
    def nested_actions(try_actions):
        """Aktionen unterhalb der obersten Ebene des Hauptablaufs (in Bedingungen, Auswahl, Bereichen).

        result() liefert laut Microsoft nur die Aktionen der ersten Ebene eines Bereichs, nicht die in
        Bedingungen. Diese Aktionen werden deshalb einzeln über actions() ausgewertet. Inhalte von
        Schleifen (Foreach/Until) können von außen nicht referenziert werden – dort zählt die Schleife selbst.
        """
        out = []

        def walk(acts, depth):
            for name, a in acts.items():
                t = a.get('type')
                if t in ('If', 'Switch', 'Scope'):
                    walk(a.get('actions', {}), depth + 1)
                    walk(a.get('else', {}).get('actions', {}), depth + 1)
                    for case in a.get('cases', {}).values():
                        walk(case.get('actions', {}), depth + 1)
                    walk(a.get('default', {}).get('actions', {}), depth + 1)
                elif depth > 0 and t not in ('InitializeVariable',):
                    out.append(name)   # auch Foreach/Until selbst, aber nicht deren Inhalt

        walk(try_actions, 0)
        return out

    def catch_scope(self, try_name, try_actions=None):
        c = self.ctx
        err = self.param(c.p_error)
        mail_name = 'Fehlermail_an_Administratoren_senden'
        cond_name = 'Bedingung_-_Fehler-Empfänger_hinterlegt'
        term_name = 'Beenden_-_Fehlgeschlagen'
        nst_name = 'Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln'
        flt_name = 'Fehlgeschlagene_Aktionen_ermitteln'
        sel_name = 'Fehlermeldungen_zusammenstellen'
        log_name = 'Fehler_in_Fehlerprotokoll_schreiben'
        run_link = ("concat('https://make.powerautomate.com/environments/', workflow()?['tags']?['environmentName'], "
                    "'/flows/', workflow()?['name'], '/runs/', workflow()?['run']?['name'])")
        # Absicherung: Scheitert oder entfällt das Zusammenstellen, steht ein Hinweistext statt eines Template-Fehlers
        meldung = ("take(join(coalesce(actions(%s)?['outputs']?['body'], "
                   "createArray('Fehlermeldung nicht ermittelbar – Details in der Flow-Ausführung')), "
                   "decodeUriComponent('%%0A')), 30000)" % q(sel_name))
        body = ('<p>Der Flow <b>@{workflow()?[\'tags\']?[\'flowDisplayName\']}</b> ist fehlgeschlagen.</p>'
                '<p>Zeitpunkt: @{formatDateTime(convertFromUtc(utcNow(), %s), \'dd.MM.yyyy HH:mm:ss\')}</p>'
                '<p>Fehler:<br>@{replace(replace(replace(replace(%s, \'&\', \'&amp;\'), \'<\', \'&lt;\'), \'>\', \'&gt;\'), decodeUriComponent(\'%%0A\'), \'<br>\')}</p>'
                '<p><a href="@{%s}">Flow-Ausführung öffnen</a></p>' % (q(self.tz), meldung, run_link))
        link = None
        if c.trigger not in ('schedule',):
            link = path_get('triggerBody()', '{Link}' if c.trigger != 'manual' else 'number')
            body += '<p>Element: @{%s}</p>' % link
        # Absichtlich geduldete Fehlschläge (Gruppe fehlt, Ordner ohne Eincheckkommentar) nicht melden
        geduldet = sorted(n for n, st in self.success_states.items() if 'Failed' in st)
        status_ok = "or(equals(item()?['status'], 'Failed'), equals(item()?['status'], 'TimedOut'))"
        if geduldet:
            status_ok = "and(%s, not(contains(createArray(%s), item()?['name'])))" % (
                status_ok, ', '.join(q(n) for n in geduldet))
        inner = {}
        nested = [n for n in self.nested_actions(try_actions or {}) if n not in geduldet]
        nested_body = None
        if nested:
            # 1a) Aktionen in Bedingungen (result() reicht nur eine Ebene tief)
            inner[nst_name] = {
                'type': 'Query', 'runAfter': {},
                'inputs': {'from': "@createArray(%s)" % ', '.join("actions(%s)" % q(n) for n in nested),
                           'where': "@%s" % status_ok},
                'description': 'Fehlgeschlagene Aktionen innerhalb von Bedingungen (dort steht die eigentliche Fehlermeldung).'}
            nested_body = "coalesce(actions(%s)?['outputs']?['body'], createArray())" % q(nst_name)
        # 1b) fehlgeschlagene Aktionen der obersten Ebene; Bedingungen, die nur wegen einer inneren Aktion
        #     gescheitert sind (ActionFailed), entfallen, sobald die innere Aktion gefunden wurde
        where = status_ok
        if nested_body:
            where = "and(%s, or(not(equals(item()?['code'], 'ActionFailed')), equals(length(%s), 0)))" % (
                status_ok, nested_body)
        inner[flt_name] = {'type': 'Query',
                           'runAfter': {nst_name: ['Succeeded', 'Failed', 'Skipped', 'TimedOut']} if nested else {},
                           'inputs': {'from': "@result(%s)" % q(try_name), 'where': "@" + where}}
        src = "@body(%s)" % q(flt_name)
        if nested_body:
            src = "@union(%s, %s)" % (nested_body, "body(%s)" % q(flt_name))
        # Text je Aktion: Fehlermeldung (error ist immer ein Objekt) und Auszug der Antwort als Text
        # (keine Eigenschaftsauswahl auf body – der kann eine Zeichenkette sein)
        inner[sel_name] = {
            'type': 'Select', 'runAfter': {flt_name: ['Succeeded']},
            'inputs': {'from': src,
                       'select': "@concat(item()?['name'], ': ', string(coalesce(item()?['error']?['message'], "
                                 "item()?['code'], item()?['status'])), if(empty(string(item()?['outputs']?['body'])), '', "
                                 "concat(' | Antwort: ', take(string(item()?['outputs']?['body']), 800))))"}}
        prev = sel_name
        # 2) Eintrag in der Fehlerprotokoll-Liste (Stamm-Websitesammlung)
        if c.p_errlog:
            item = {'dataset': '@' + self.param(c.p_sitecoll), 'table': '@' + self.param(c.p_errlog),
                    'item/Title': "@{take(workflow()?['tags']?['flowDisplayName'], 255)}",
                    'item/Unterweb': (c.web_path or '(Stammweb)')[:255],
                    'item/Liste': (c.list_title or 'Website-Workflow')[:255],
                    'item/Fehlermeldung': '@{%s}' % meldung,
                    'item/Ausfuehrung': '@{%s}' % run_link,
                    'item/Zeitpunkt': '@utcNow()',
                    'item/FlowId': "@{workflow()?['name']}",
                    'item/LaufId': "@{workflow()?['run']?['name']}",
                    'item/Umgebung': "@{workflow()?['tags']?['environmentName']}"}
            if link and c.trigger != 'manual':
                item['item/ElementLink'] = '@{%s}' % link
            inner[log_name] = {
                'type': 'OpenApiConnection', 'runAfter': {sel_name: ['Succeeded', 'Failed', 'Skipped']},
                'inputs': {'host': {'connectionName': 'shared_sharepointonline', 'operationId': 'PostItem', 'apiId': SP_API},
                           'parameters': item, 'authentication': "@parameters('$authentication')"},
                'description': 'Fehler in die Liste bsbf_FehlerprotokollListe der Stamm-Websitesammlung schreiben. '
                               'Schlägt das fehl, wird trotzdem die Fehlermail gesendet.'}
            prev = log_name
        mail = {'type': 'OpenApiConnection', 'runAfter': {},
                'inputs': {'host': {'connectionName': 'shared_office365', 'operationId': 'SendEmailV2', 'apiId': OL_API},
                           'parameters': {'emailMessage/To': '@' + err,
                                          'emailMessage/Subject': "Power Automate – Fehler im Flow @{workflow()?['tags']?['flowDisplayName']}",
                                          'emailMessage/Body': body, 'emailMessage/Importance': 'High'},
                           'authentication': "@parameters('$authentication')"}}
        cond_expr = [{'not': {'equals': ['@empty(%s)' % err, True]}}]
        if c.p_errlog:
            # Normalfall: Benachrichtigung über den Flow „Fehlerbenachrichtigung“ (Protokolleintrag);
            # direkte Mail nur, wenn das Schreiben ins Protokoll gescheitert ist.
            cond_expr.append({'not': {'equals': ["@actions(%s)?['status']" % q(log_name), 'Succeeded']}})
            cond_name = 'Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt'
        inner[cond_name] = {'type': 'If', 'runAfter': {prev: ['Succeeded', 'Failed', 'Skipped', 'TimedOut']},
                            'expression': {'and': cond_expr},
                            'actions': {mail_name: mail}}
        inner[term_name] = {'type': 'Terminate', 'runAfter': {cond_name: ['Succeeded', 'Failed', 'Skipped', 'TimedOut']},
                            'inputs': {'runStatus': 'Failed', 'runError': {'code': 'Fehler', 'message': 'Der Hauptablauf ist fehlgeschlagen.'}}}
        if self.refetch_names:
            del_name = 'Bedingung_-_Element_inzwischen_gelöscht'
            inner = {del_name: {
                'type': 'If', 'runAfter': {},
                'expression': {'or': [{'equals': ["@outputs(%s)?['statusCode']" % q(rf), 404]}
                                      for rf in self.refetch_names]},
                'actions': {'Beenden_-_Element_gelöscht': {
                    'type': 'Terminate', 'runAfter': {},
                    'inputs': {'runStatus': 'Cancelled'},
                    'description': 'Das Element wurde vor dem Lauf gelöscht – nichts zu tun, keine Fehlermail.'}},
                'else': {'actions': inner},
                'description': 'Gelöschtes Element ist kein Fehler (Neuabruf liefert 404).'}}
        return {'type': 'Scope', 'runAfter': {try_name: ['Failed', 'TimedOut']},
                'actions': inner,
                'description': 'Fehlerbehandlung (Try/Catch nach Microsoft-Empfehlung): Eintrag im Fehlerprotokoll, '
                               'Benachrichtigung und Lauf als fehlgeschlagen markieren.'}

    def parameters_block(self):
        params = {'$connections': {'defaultValue': {}, 'type': 'Object'},
                  '$authentication': {'defaultValue': {}, 'type': 'SecureObject'}}
        for pname in sorted(self.used_params):
            ev = self.ctx.config['_envvars_by_param'][pname]
            params[pname] = {'defaultValue': ev['flow_default'], 'type': ev['flow_type'],
                             'metadata': {'schemaName': ev['schema'], 'description': ev['description']}}
        return params


# ---------------------------------------------------------------------- Hilfsfunktionen

def decode_entities(t):
    import html as _html
    return _html.unescape(t).replace('\xa0', ' ')


def looks_like_address_list(val):
    """Reiner Text aus durch ; getrennten Teilen, davon mindestens einer eine Mailadresse."""
    if '@{' in val or val.startswith('@') or '<' in val or '\n' in val:
        return False
    parts = [p.replace('&nbsp;', '').strip() for p in re.split(r'[;,]', val)]
    parts = [p for p in parts if p]
    return len(parts) > 0 and any(re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', p) for p in parts) and \
        all(' ' not in p for p in parts)


def flatten_seq(node):
    """Verschachtelte Abfolgen zu einer flachen Liste auflösen."""
    out = []
    for n in node['items'] if node['k'] == 'seq' else [node]:
        if n['k'] == 'seq':
            out.extend(flatten_seq(n))
        else:
            out.append(n)
    return out


def fields_read_model(model):
    r = set()

    def tpl(t):
        if t and t.get('v') == 'tpl':
            for kind, val in t['parts']:
                if kind == 'item':
                    r.add(val)
        elif t and t.get('v') == 'field':
            r.add(t['field'])

    def cond(c):
        if not c:
            return
        if c.get('c') in ('and', 'or'):
            cond(c['l'])
            cond(c['r'])
        elif c.get('c') == 'cmp':
            tpl(c['left'])
            tpl(c.get('right'))

    for n in walk(model):
        k = n['k']
        if k == 'if':
            cond(n['cond'])
        elif k == 'mail':
            tpl(n['subject'])
            tpl(n['body'])
            for rr in n['to'] + n['cc'] + n['bcc']:
                if rr['r'] == 'tpl':
                    tpl({'v': 'tpl', 'parts': rr['parts']})
        elif k in ('setvar', 'setfield'):
            tpl(n['value'])
        elif k == 'update':
            for _, _, v in n['fields']:
                tpl(v)
        elif k == 'log':
            tpl(n['msg'])
    return r


def obj_to_expr(e):
    """Bedingungsobjekt (If-Ausdruck) in einen einzelnen Ausdruck umwandeln."""
    def arg(a):
        if isinstance(a, bool):
            return 'true' if a else 'false'
        if isinstance(a, (int, float)):
            return repr(a)
        if isinstance(a, str) and a.startswith('@'):
            return a[1:]
        return q(a)
    (k, v), = e.items()
    if k in ('and', 'or'):
        if len(v) == 1:
            return obj_to_expr(v[0])
        return '%s(%s)' % (k, ', '.join(obj_to_expr(x) for x in v))
    if k == 'not':
        return 'not(%s)' % obj_to_expr(v)
    return '%s(%s)' % (k, ', '.join(arg(a) for a in v))


def caml_to_odata(where, gen, list_id):
    """Einfache CAML-Where-Klausel in einen OData-Filter übersetzen."""
    if where is None or len(where) == 0:
        return ''

    def val(v, ftype):
        t = (v.get('Type') or ftype or 'Text')
        txt = v.text or ''
        if t == 'Boolean':
            return '1' if txt.strip().lower() in ('1', 'true', 'ja', 'yes') else '0'
        if t in ('Number', 'Counter', 'Integer', 'Currency'):
            return txt
        return "'%s'" % txt.replace("'", "''")

    def conv(e):
        tag = e.tag
        if tag in ('And', 'Or'):
            a, b = list(e)[:2]
            return '(%s %s %s)' % (conv(a), tag.lower(), conv(b))
        fr = e.find('FieldRef')
        name = fr.get('Name') if fr is not None else ''
        v = e.find('Value')
        ops = {'Eq': 'eq', 'Neq': 'ne', 'Lt': 'lt', 'Gt': 'gt', 'Leq': 'le', 'Geq': 'ge'}
        if tag in ops and v is not None:
            return '%s %s %s' % (name, ops[tag], val(v, None))
        if tag == 'IsNull':
            return '%s eq null' % name
        if tag == 'IsNotNull':
            return '%s ne null' % name
        if tag == 'Contains' and v is not None:
            return "substringof(%s, %s)" % (val(v, None), name)
        if tag == 'BeginsWith' and v is not None:
            return "startswith(%s, %s)" % (name, val(v, None))
        gen.notes.append('CAML-Element %s nicht übersetzt.' % tag)
        return ''
    f = conv(list(where)[0])
    if f.startswith('(') and f.endswith(')'):
        f = f[1:-1]
    return f
