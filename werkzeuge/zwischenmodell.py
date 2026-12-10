# -*- coding: utf-8 -*-
"""
Gemeinsames Zwischenmodell für die Umsetzung von Nintex- und SharePoint-Designer-2010-Workflows
nach Power Automate.

Knoten (dict, Schlüssel 'k'):
  seq       items=[Knoten]                       Abfolge
  par       branches=[seq]                       parallele Zweige
  if        cond, then=seq, else_=seq|None       Bedingung
  switch    on=Wert, cases=[(wert, seq)], default=seq|None
  sm        var, initial, states=[(name, seq)]   Zustandsautomat (Nintex State Machine)
  setstate  state                                nächsten Zustand setzen
  mail      to, cc, bcc=[Empfänger], subject, body (Vorlage), importance, attach
  setfield  field, ftype, value                  Feld im aktuellen Element setzen
  update    this(bool), list, fields=[(name, typ, Wert)]
  setvar    var, vtype, value
  log       msg (Vorlage)                        Eintrag ins Workflow-Verlaufsprotokoll
  delay     minutes
  query     list_title, list_id, caml, out       Liste abfragen
  collection op, target, out, delim             Sammlungsoperation
  foreach   target, value, body=seq
  startwf   name, wait
  terminate msg (Vorlage)
  unknown   type, info

Werte (dict, Schlüssel 'v'):
  tpl     parts=[Teil]                 Text mit Platzhaltern
  field   field, ftype, coercion       Feld des aktuellen Elements
  var     name
  cross   list_id, field, compare, value
  num/bool/null

Vorlagenteile:
  ('text', str) | ('item', feldname) | ('var', name) | ('common', name)

Bedingungen (dict, Schlüssel 'c'):
  cmp   op, left, right                op: Equal, NotEqual, Contains, IsEmpty, NotIsEmpty,
                                           LessThan, LessThanOrEqual, GreaterThan, GreaterThanOrEqual,
                                           StartsWith, NotStartsWith, EndsWith, NotContains
  and / or   l, r
  true

Empfänger (dict, Schlüssel 'r'):
  user   account (z. B. buero\\g940572)
  email  address
  group  name (SharePoint-Gruppe)
  tpl    parts (Platzhalter, z. B. Personenfeld oder Variable)
"""

import re

TOKEN_RE = re.compile(r'\{(ItemProperty|WorkflowVariable|Common):([^}]*)\}')


def parse_template(text):
    """Text mit Nintex-Platzhaltern in Vorlagenteile zerlegen."""
    parts = []
    if text is None:
        return {'v': 'tpl', 'parts': []}
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            parts.append(('text', text[pos:m.start()]))
        kind = {'ItemProperty': 'item', 'WorkflowVariable': 'var', 'Common': 'common'}[m.group(1)]
        parts.append((kind, m.group(2)))
        pos = m.end()
    if pos < len(text):
        parts.append(('text', text[pos:]))
    return {'v': 'tpl', 'parts': parts}


def tpl_is_empty(t):
    return t is None or (t.get('v') == 'tpl' and all(p[0] == 'text' and not p[1].strip() for p in t['parts']))


def tpl_text(t):
    """Vorlage als lesbaren Text (für Protokolle und Pseudocode)."""
    if t is None:
        return ''
    if t.get('v') != 'tpl':
        return value_text(t)
    out = []
    for kind, val in t['parts']:
        if kind == 'text':
            out.append(val)
        elif kind == 'item':
            out.append('{Feld:%s}' % val)
        elif kind == 'var':
            out.append('{Var:%s}' % val)
        else:
            out.append('{%s}' % val)
    return ''.join(out)


def value_text(v):
    if v is None:
        return 'null'
    k = v.get('v')
    if k == 'tpl':
        return '"' + tpl_text(v) + '"'
    if k == 'field':
        return 'Feld[%s:%s]' % (v['field'], v.get('ftype') or '?')
    if k == 'var':
        return 'Var[%s]' % v['name']
    if k == 'cross':
        return 'Liste%s[%s wo %s=%r]' % (v.get('list_id'), v.get('field'), v.get('compare'), v.get('value'))
    if k in ('num', 'bool'):
        return str(v['value'])
    return repr(v)


def cond_text(c):
    if c is None:
        return 'WAHR'
    k = c['c']
    if k == 'true':
        return 'WAHR'
    if k in ('and', 'or'):
        return '(%s %s %s)' % (cond_text(c['l']), 'UND' if k == 'and' else 'ODER', cond_text(c['r']))
    return '%s %s %s' % (value_text(c['left']), c['op'], value_text(c.get('right')))


def recip_text(r):
    k = r['r']
    if k == 'user':
        return 'Konto:' + r['account']
    if k == 'email':
        return 'Mail:' + r['address']
    if k == 'group':
        return 'SP-Gruppe:' + r['name']
    return 'Ausdruck:' + tpl_text(r)


def pseudo(node, ind=0, out=None):
    """Zwischenmodell als eingerückten Pseudocode ausgeben."""
    if out is None:
        out = []
    p = '  ' * ind
    k = node['k']
    if k == 'seq':
        for n in node['items']:
            pseudo(n, ind, out)
    elif k == 'par':
        out.append(p + 'PARALLEL (%d Zweige)' % len(node['branches']))
        for i, b in enumerate(node['branches'], 1):
            out.append(p + '  ZWEIG %d' % i)
            pseudo(b, ind + 2, out)
    elif k == 'if':
        out.append(p + 'WENN ' + cond_text(node['cond']))
        pseudo(node['then'], ind + 1, out)
        if node.get('else_') and node['else_']['items']:
            out.append(p + 'SONST')
            pseudo(node['else_'], ind + 1, out)
    elif k == 'switch':
        out.append(p + 'AUSWAHL ' + value_text(node['on']))
        for val, s in node['cases']:
            out.append(p + '  FALL %r' % val)
            pseudo(s, ind + 2, out)
        if node.get('default'):
            out.append(p + '  ANDERNFALLS')
            pseudo(node['default'], ind + 2, out)
    elif k == 'sm':
        out.append(p + 'ZUSTANDSAUTOMAT start=%s' % node['initial'])
        for name, s in node['states']:
            out.append(p + '  ZUSTAND %s' % name)
            pseudo(s, ind + 2, out)
    elif k == 'setstate':
        out.append(p + 'NÄCHSTER ZUSTAND = %s' % node['state'])
    elif k == 'mail':
        out.append(p + 'MAIL an=[%s] cc=[%s] bcc=[%s]' % (
            ', '.join(recip_text(r) for r in node['to']),
            ', '.join(recip_text(r) for r in node['cc']),
            ', '.join(recip_text(r) for r in node['bcc'])))
        out.append(p + '     Betreff: ' + tpl_text(node['subject']))
        body = re.sub(r'<[^>]+>', ' ', tpl_text(node['body']))
        body = re.sub(r'&nbsp;', ' ', body)
        body = re.sub(r'\s+', ' ', body).strip()
        out.append(p + '     Text: ' + body[:300])
        if node.get('attach'):
            out.append(p + '     (Anhänge des Elements mitsenden)')
    elif k == 'setfield':
        out.append(p + 'FELD SETZEN %s (%s) = %s' % (node['field'], node.get('ftype'), value_text(node['value'])))
    elif k == 'update':
        out.append(p + 'ELEMENT AKTUALISIEREN %s: %s' % (
            'aktuelles' if node['this'] else node.get('list'),
            '; '.join('%s=%s' % (f, value_text(v)) for f, t, v in node['fields'])))
    elif k == 'setvar':
        out.append(p + 'VAR %s (%s) = %s' % (node['var'], node.get('vtype'), value_text(node['value'])))
    elif k == 'log':
        out.append(p + 'PROTOKOLL "%s"' % tpl_text(node['msg'])[:200])
    elif k == 'delay':
        out.append(p + 'WARTEN %s Minuten' % node['minutes'])
    elif k == 'query':
        out.append(p + 'ABFRAGE Liste "%s" -> Var[%s]  CAML: %s' % (node['list_title'], node['out'], node['caml'][:300]))
    elif k == 'collection':
        out.append(p + 'SAMMLUNG %s Var[%s] -> Var[%s] Trenner=%r' % (node['op'], node['target'], node['out'], node.get('delim')))
    elif k == 'foreach':
        out.append(p + 'FÜR JEDES Var[%s] IN Var[%s]' % (node['value'], node['target']))
        pseudo(node['body'], ind + 1, out)
    elif k == 'startwf':
        out.append(p + 'WORKFLOW STARTEN %s (warten=%s)' % (node['name'], node.get('wait')))
    elif k == 'terminate':
        out.append(p + 'BEENDEN "%s"' % tpl_text(node.get('msg')))
    else:
        out.append(p + 'UNBEKANNT %s %s' % (node.get('type'), node.get('info', '')))
    return out


def walk(node):
    """Alle Knoten (Tiefensuche) liefern."""
    yield node
    k = node['k']
    if k == 'seq':
        for n in node['items']:
            yield from walk(n)
    elif k == 'par':
        for b in node['branches']:
            yield from walk(b)
    elif k == 'if':
        yield from walk(node['then'])
        if node.get('else_'):
            yield from walk(node['else_'])
    elif k == 'switch':
        for _, s in node['cases']:
            yield from walk(s)
        if node.get('default'):
            yield from walk(node['default'])
    elif k == 'sm':
        for _, s in node['states']:
            yield from walk(s)
    elif k == 'foreach':
        yield from walk(node['body'])
