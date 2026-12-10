# -*- coding: utf-8 -*-
"""
Liest SharePoint-Designer-2010-Workflows (.xoml + .xoml.rules) in das Zwischenmodell (zwischenmodell.py).

Unterstützt werden die Aktivitäten, die im Export vorkommen:
Sequence, IfElse/IfElseBranch (Regelbedingungen), Lookup, CoerceString, DynamicString, SetField,
Clear/AddToHashtable + UpdateItem, Clear/AddToArrayList + Email, LogToHistoryList, Terminate.
Alles andere wird als 'unknown' gekennzeichnet (und im Bericht ausgewiesen).
"""

import os
import re
import xml.etree.ElementTree as ET

from zwischenmodell import parse_template

WF_NS = 'http://schemas.microsoft.com/winfx/2006/xaml/workflow'
X_NS = 'http://schemas.microsoft.com/winfx/2006/xaml'
XNAME = '{%s}Name' % X_NS
BIND_RE = re.compile(r'\{ActivityBind\s+(\w+),Path=(\w+)\}')
REF_RE = re.compile(r'\[%(\w+)\.ReturnValue%\]')


def _local(tag):
    return tag.split('}')[-1]


def _bind(text):
    """'{ActivityBind ID7,Path=ReturnValue}' -> 'ID7'."""
    if not text:
        return None
    m = BIND_RE.match(text.strip())
    return m.group(1) if m and m.group(1) != 'ROOT' else None


def _child_bind(el, prop):
    """<X.Prop><ActivityBind Name="ID7" Path="ReturnValue" /></X.Prop>."""
    for c in el:
        if _local(c.tag).endswith('.' + prop):
            for b in c:
                if _local(b.tag) == 'ActivityBind':
                    return b.get('Name')
    return _bind(el.get(prop))


# ---------------------------------------------------------------------------------------------
#  Regeln (.xoml.rules)
# ---------------------------------------------------------------------------------------------

def _strings(el):
    """Alle String-Primitive in Dokumentreihenfolge."""
    out = []
    for e in el.iter():
        if _local(e.tag) in ('String',) and e.text is not None:
            out.append(e.text)
        elif _local(e.tag) == 'String' and e.text is None:
            out.append('')
    return out


def parse_rules(path):
    """Regelbedingungen in Bedingungen des Zwischenmodells übersetzen."""
    rules = {}
    if not os.path.exists(path):
        return rules
    root = ET.fromstring(open(path, encoding='utf-8-sig').read())
    for rc in root.iter():
        if _local(rc.tag) != 'RuleExpressionCondition':
            continue
        name = rc.get('Name')
        expr = rc
        methods = [e.get('MethodName') for e in expr.iter() if _local(e.tag) == 'CodeMethodReferenceExpression']
        strs = _strings(expr)
        bools = [e.text for e in expr.iter() if _local(e.tag) == 'Boolean']
        cond = None
        # Muster: Helper.Compare(__context, "<Operator>", CustomLookupString(..., "<Feld>"), "<Wert>") == true
        if 'Compare' in methods and 'CustomLookupString' in methods and len(strs) >= 2:
            op = strs[0]
            field = strs[1]
            value = strs[2] if len(strs) > 2 else ''
            cond = {'c': 'cmp', 'op': op, 'left': {'v': 'field', 'field': field, 'ftype': None},
                    'right': parse_template(value)}
            if bools and bools[0].strip().lower() == 'false':
                cond = {'c': 'cmp', 'op': {'IsEmpty': 'NotIsEmpty', 'NotIsEmpty': 'IsEmpty',
                                            'Equal': 'NotEqual', 'NotEqual': 'Equal'}.get(op, op),
                        'left': cond['left'], 'right': cond['right']}
        if cond is None:
            cond = {'c': 'unknown', 'raw': ET.tostring(expr, encoding='unicode')[:500]}
        rules[name] = cond
    return rules


# ---------------------------------------------------------------------------------------------
#  XOML
# ---------------------------------------------------------------------------------------------

class _Ctx:
    def __init__(self, rules):
        self.rules = rules
        self.values = {}      # x:Name -> Wert (field/tpl)
        self.arrays = {}      # x:Name -> [Empfänger]
        self.hashes = {}      # x:Name -> [(Feld, Wert)]

    def value_of(self, ref):
        return self.values.get(ref, {'v': 'tpl', 'parts': [('text', '')]})


def _value_to_parts(v):
    if v.get('v') == 'field':
        return [('item', v['field'])]
    if v.get('v') == 'tpl':
        return list(v['parts'])
    return [('text', '')]


def _dyn_string(ctx, text):
    parts = []
    pos = 0
    for m in REF_RE.finditer(text or ''):
        if m.start() > pos:
            parts.append(('text', text[pos:m.start()]))
        parts.extend(_value_to_parts(ctx.value_of(m.group(1))))
        pos = m.end()
    if pos < len(text or ''):
        parts.append(('text', text[pos:]))
    return {'v': 'tpl', 'parts': parts}


def _recipient(v):
    v = (v or '').strip()
    if '|' in v:
        v = v.split('|')[-1]
    if '\\' in v:
        return {'r': 'user', 'account': v.lower()}
    if '@' in v:
        return {'r': 'email', 'address': v}
    return {'r': 'group', 'name': v}


def _parse_seq(ctx, el):
    items = []
    for c in el:
        n = _parse_activity(ctx, c)
        if n is not None:
            items.append(n)
    return {'k': 'seq', 'items': items}


def _parse_activity(ctx, el):
    t = _local(el.tag)
    name = el.get(XNAME)
    if '.' in t:                      # Eigenschaftselemente (z. B. IfElseBranchActivity.Condition)
        return None
    if t in ('OnWorkflowActivated', 'ApplyActivation'):
        return None
    if t == 'SequenceActivity':
        return _parse_seq(ctx, el)
    if t == 'IfElseActivity':
        branches = [b for b in el if _local(b.tag) == 'IfElseBranchActivity']
        return _if_chain(ctx, branches)
    if t == 'LookupActivity':
        lid = el.get('ListId') or ''
        if 'Path=__list' in lid:
            ctx.values[name] = {'v': 'field', 'field': el.get('FieldName'), 'ftype': None,
                                'lookup_function': el.get('LookupFunction')}
        else:
            ctx.values[name] = {'v': 'tpl', 'parts': [('text', '')], 'unsupported': 'LookupActivity andere Liste'}
        return None
    if t == 'CoerceStringActivity':
        src = _child_bind(el, 'Value')
        v = dict(ctx.value_of(src))
        v['coercion'] = el.get('CoercionFunction')
        ctx.values[name] = v
        return None
    if t == 'DynamicStringActivity':
        ctx.values[name] = _dyn_string(ctx, el.get('Value'))
        return None
    if t == 'SetFieldActivity':
        src = _child_bind(el, 'Value')
        val = ctx.value_of(src) if src else parse_template(el.get('Value'))
        return {'k': 'setfield', 'field': el.get('FieldName'), 'ftype': None, 'value': val}
    if t == 'ClearHashtableActivity':
        ctx.hashes[name] = []
        return None
    if t == 'AddToHashtableActivity':
        coll = _bind(el.get('Collection'))
        src = _child_bind(el, 'Value')
        val = ctx.value_of(src) if src else parse_template(el.get('Value'))
        ctx.hashes.setdefault(coll, []).append((el.get('Key'), None, val))
        return None
    if t == 'UpdateItemActivity':
        coll = _bind(el.get('ItemProperties'))
        this = 'Path=__item' in (el.get('ListItem') or '')
        return {'k': 'update', 'this': this, 'list': '', 'fields': list(ctx.hashes.get(coll, []))}
    if t == 'ClearArrayListActivity':
        ctx.arrays[name] = []
        return None
    if t == 'AddToArrayListActivity':
        coll = _bind(el.get('ReturnValue'))
        ctx.arrays.setdefault(coll, []).append(_recipient(el.get('Value')))
        return None
    if t == 'EmailActivity':
        def recips(prop):
            ref = _bind(el.get(prop))
            if ref and ref in ctx.arrays:
                return list(ctx.arrays[ref])
            if ref:
                return [{'r': 'tpl', 'parts': _value_to_parts(ctx.value_of(ref))}]
            raw = el.get(prop)
            if raw and raw != '{x:Null}':
                return [_recipient(x) for x in raw.split(';') if x.strip()]
            return []
        def text(prop):
            ref = _child_bind(el, prop)
            return ctx.value_of(ref) if ref else parse_template(el.get(prop) or '')
        return {'k': 'mail', 'to': recips('To'), 'cc': recips('CC'), 'bcc': recips('BCC'), 'from': [],
                'subject': text('Subject'), 'body': text('Body'), 'importance': 'Normal', 'attach': False,
                'html': True}
    if t == 'LogToHistoryListActivity':
        ref = _bind(el.get('HistoryDescription'))
        msg = ctx.value_of(ref) if ref else parse_template(el.get('HistoryDescription'))
        return {'k': 'log', 'msg': msg}
    if t == 'TerminateActivity':
        ref = _bind(el.get('Error'))
        msg = ctx.value_of(ref) if ref else parse_template(el.get('Error'))
        return {'k': 'terminate', 'msg': msg}
    return {'k': 'unknown', 'type': t, 'info': name}


def _if_chain(ctx, branches):
    if not branches:
        return {'k': 'seq', 'items': []}
    b = branches[0]
    cond_ref = None
    for c in b:
        if _local(c.tag) == 'IfElseBranchActivity.Condition':
            for r in c:
                cond_ref = r.get('ConditionName')
    body = _parse_seq(ctx, b)
    if cond_ref is None:               # letzter Zweig ohne Bedingung = Sonst
        return body
    rest = _if_chain(ctx, branches[1:]) if len(branches) > 1 else None
    if rest is not None and rest['k'] != 'seq':
        rest = {'k': 'seq', 'items': [rest]}
    return {'k': 'if', 'cond': ctx.rules.get(cond_ref, {'c': 'unknown'}), 'then': body, 'else_': rest}


def parse_xoml(folder, name):
    """Gibt (meta, modell) zurück. folder = Ordner mit <name>.xoml."""
    xoml = os.path.join(folder, name + '.xoml')
    rules = parse_rules(xoml + '.rules')
    root = ET.fromstring(open(xoml, encoding='utf-8-sig').read())
    ctx = _Ctx(rules)
    items = []
    for c in root:
        n = _parse_activity(ctx, c)
        if n is not None:
            items.append(n)
    meta = {'title': name, 'description': '', 'variables': [], 'source_type': 'SPD2010'}
    cfg = xoml + '.wfconfig.xml'
    if os.path.exists(cfg):
        c = ET.fromstring(open(cfg, encoding='utf-8-sig').read())
        tmpl = c.find('Template')
        if tmpl is not None:
            meta['description'] = tmpl.get('Description') or ''
            meta['start_manual'] = (tmpl.get('AllowManual') or '').lower() == 'true'
            meta['start_create'] = (tmpl.get('AutoStartCreate') or '').lower() == 'true'
            meta['start_change'] = (tmpl.get('AutoStartChange') or '').lower() == 'true'
    return meta, {'k': 'seq', 'items': items}
