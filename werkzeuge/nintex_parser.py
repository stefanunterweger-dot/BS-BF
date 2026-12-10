# -*- coding: utf-8 -*-
"""
Liest Nintex-Workflow-Exporte (.nwf, Nintex Workflow 2016) in das Zwischenmodell (zwischenmodell.py).
"""

import xml.etree.ElementTree as ET
from zwischenmodell import parse_template

XSI_TYPE = '{http://www.w3.org/2001/XMLSchema-instance}type'


def load_nwf(path):
    """Äußere Hülle und inneren Workflow (ExportedWorkflow) laden."""
    raw = open(path, encoding='utf-8-sig').read()
    outer = ET.fromstring(raw)
    ser = outer.find('ExportedWorkflowSeralized').text.lstrip('﻿')
    return outer, ET.fromstring(ser)


def _short_type(a):
    return (a.findtext('Type') or '').split('.')[-1]


def _params(a):
    ps = a.find('Parameters')
    return {p.get('Name'): p for p in ps} if ps is not None else {}


def _prim(p, default=''):
    if p is None:
        return default
    pv = p.find('PrimitiveValue')
    return pv.get('Value') if pv is not None else default


def _children(a):
    ch = a.find('ChildActivities')
    return list(ch.findall('NWActionConfig')) if ch is not None else []


def _seq(items):
    return {'k': 'seq', 'items': [i for i in items if i is not None]}


def parse_value(el, vtype_hint=None):
    """Einen Wert-Container (Parameter, Param, FieldReference) auswerten."""
    if el is None:
        return {'v': 'tpl', 'parts': []}
    ll = el.find('ListLookup')
    if ll is not None:
        return _lookup(ll, el.findtext('Coercion'))
    sr = el.findtext('SpecialReference')
    if sr:
        return {'v': 'tpl', 'parts': [('common', sr)]}
    wcd = el.find('WorkflowContextData')
    if wcd is not None and wcd.get('Name'):
        return {'v': 'tpl', 'parts': [('common', wcd.get('Name'))]}
    var = el.find('Variable')
    pv = el.find('PrimitiveValue')
    if var is not None and var.get('Name') and (pv is None or el.tag in ('Param',)):
        return {'v': 'var', 'name': var.get('Name'), 'vtype': var.get('Type')}
    if pv is not None:
        val = pv.get('Value')
        vt = pv.get('ValueType')
        if vt == 'Boolean':
            return {'v': 'bool', 'value': (val or '').lower() == 'true'}
        t = parse_template(val)
        t['vtype'] = vt
        return t
    if var is not None and var.get('Name'):
        return {'v': 'var', 'name': var.get('Name'), 'vtype': var.get('Type')}
    return {'v': 'tpl', 'parts': []}


def _lookup(ll, coercion=None):
    lt = ll.get('LookupType')
    f = ll.find('Field')
    if lt == 'ThisItemLookup':
        return {'v': 'field', 'field': f.get('Name'), 'ftype': f.get('Type'), 'coercion': coercion}
    if lt == 'CrossItemLookup':
        cf = ll.find('CompareField')
        pv = ll.find('PrimitiveValue')
        vr = ll.find('Variable')
        if pv is not None:
            cval = parse_template(pv.get('Value'))
        elif vr is not None and vr.get('Name'):
            cval = {'v': 'var', 'name': vr.get('Name'), 'vtype': vr.get('Type')}
        else:
            cval = {'v': 'tpl', 'parts': []}
        return {'v': 'cross', 'list_id': (ll.findtext('ListId') or '').strip('{}').lower(),
                'field': f.get('Name') if f is not None else None, 'ftype': f.get('Type') if f is not None else None,
                'compare': cf.get('Name') if cf is not None else None,
                'compare_type': cf.get('Type') if cf is not None else None,
                'value': cval, 'coercion': coercion}
    return {'v': 'tpl', 'parts': [('text', '')], 'unknown_lookup': lt}


def parse_condition(c):
    if c is None:
        return {'c': 'true'}
    t = c.get(XSI_TYPE)
    if t == 'ConditionPair':
        op = (c.get('Operator') or 'And').lower()
        return {'c': 'and' if op == 'and' else 'or',
                'l': parse_condition(c.find('Left')), 'r': parse_condition(c.find('Right'))}
    params = {p.get('Name'): p for p in c.iter('Param')}
    op = _prim(params.get('operator'), 'Equal')
    return {'c': 'cmp', 'op': op, 'left': parse_value(params.get('left')),
            'right': parse_value(params.get('right')), 'name': c.get('Name')}


def _recipient_from_userid(uid):
    uid = (uid or '').strip()
    if not uid:
        return None
    if '{' in uid and '}' in uid:
        t = parse_template(uid)
        return {'r': 'tpl', 'parts': t['parts']}
    if '|' in uid:
        uid = uid.split('|')[-1]
    if '@' in uid and '\\' not in uid:
        return {'r': 'email', 'address': uid}
    if '\\' in uid:
        return {'r': 'user', 'account': uid.lower()}
    return {'r': 'group', 'name': uid}


def parse_recipients_list(el):
    """CcList/BccList: <User><UserID>…</UserID><IsSPGroup>…</IsSPGroup></User>."""
    out = []
    if el is None:
        return out
    for u in el.findall('User'):
        uid = u.findtext('UserID')
        if (u.findtext('IsSPGroup') or '').lower() == 'true':
            out.append({'r': 'group', 'name': uid})
            continue
        r = _recipient_from_userid(uid)
        if r:
            out.append(r)
    return out


def parse_approvers(a):
    out = []
    ap = a.find('Approvers')
    if ap is None:
        return out
    for x in ap.findall('Approver'):
        pt = x.get('PrincipalType')
        uid = x.get('User')
        if pt == 'SharePointGroup':
            out.append({'r': 'group', 'name': uid})
        else:
            # mehrere Werte durch ; getrennt möglich
            for part in (uid or '').split(';'):
                r = _recipient_from_userid(part)
                if r:
                    out.append(r)
    return out


def parse_action(a):
    t = _short_type(a)
    ps = _params(a)
    kids = [parse_action(c) for c in _children(a)]
    cu = a.findtext('ConditionUse')
    enabled = (a.findtext('Enabled') or 'true').lower() == 'true'
    if not enabled:
        return {'k': 'seq', 'items': [], 'disabled': t}

    if t in ('WFSequenceAdapter', 'NWBusinessProcessAdapter'):
        return _seq(kids)
    if t == 'WFParallelAdapter':
        return {'k': 'par', 'branches': [k if k['k'] == 'seq' else _seq([k]) for k in kids]}
    if t == 'NWRunIf2Adapter':
        return {'k': 'if', 'cond': parse_condition(a.find('Condition')), 'then': _seq(kids), 'else_': None}
    if t == 'WFIfElseAdapter':
        # Bedingung hängt am Container. Zweig 1 = linkes Label = NEIN, Zweig 2 = rechtes Label = JA
        # (belegt durch die kompilierte XOML im Export: dort trägt der zweite NWF-Zweig die Bedingung)
        branches = kids + [_seq([])] * (2 - len(kids))
        return {'k': 'if', 'cond': parse_condition(a.find('Condition')), 'then': branches[1], 'else_': branches[0]}
    if t == 'WFIfElseBranchAdapter':
        return _seq(kids)
    if t == 'NWSwitchAdapter':
        var = ps.get('SwitchVariable')
        on = parse_value(var)
        cases, default = [], None
        for c in _children(a):
            val = _prim(_params(c).get('Value'))
            body = _seq([parse_action(x) for x in _children(c)])
            if val in ('', 'Other', 'Andere'):
                default = body
            else:
                cases.append((val, body))
        return {'k': 'switch', 'on': on, 'cases': cases, 'default': default}
    if t == 'NWSwitchBranchAdapter':
        return _seq(kids)
    if t == 'NWStateMachine2Adapter':
        states = []
        for c in _children(a):
            # Zweig = WFSequenceAdapter mit genau einem NWState2Adapter
            st = c
            while _short_type(st) == 'WFSequenceAdapter' and len(_children(st)) == 1:
                st = _children(st)[0]
            name = _prim(_params(st).get('State'))
            cond = parse_condition(st.find('Condition'))
            match = name
            if cond.get('c') == 'cmp' and cond['right'].get('v') == 'tpl':
                match = ''.join(p[1] for p in cond['right']['parts'] if p[0] == 'text') or name
            states.append((match, _seq([parse_action(x) for x in _children(st)])))
        return {'k': 'sm', 'var': _prim(ps.get('VariableName')), 'initial': _prim(ps.get('InitialState')), 'states': states}
    if t == 'NWState2Adapter':
        return _seq(kids)
    if t == 'NWStateChangeAdapter':
        return {'k': 'setstate', 'state': _prim(ps.get('State'))}
    if t == 'NWSendMessageAdapter':
        m = a.find('Message')
        return {'k': 'mail',
                'to': parse_approvers(a),
                'cc': parse_recipients_list(m.find('CcList')),
                'bcc': parse_recipients_list(m.find('BccList')),
                'from': parse_recipients_list(m.find('From')),
                'subject': parse_template(m.findtext('Subject')),
                'body': parse_template(m.findtext('Body')),
                'importance': m.findtext('Priority') or 'Normal',
                'attach': (m.findtext('AttachFile') or '').lower() == 'true',
                'html': (m.findtext('IsHtmlMessage') or 'true').lower() == 'true'}
    if t == 'NWWriteToHistoryListAdapter':
        return {'k': 'log', 'msg': parse_template(_prim(ps.get('Message')))}
    if t == 'SPSetFieldWithKeyAdapter':
        return {'k': 'setfield', 'field': _prim(ps.get('LookupField')),
                'ftype': _prim(ps.get('LookupFieldType')), 'value': parse_value(ps.get('LookupFieldValue'))}
    if t == 'SPUpdateItemWithKeyAdapter':
        fields = []
        frs = a.find('FieldReferences')
        for fr in (frs if frs is not None else []):
            # Name = Anzeigename, Value = interner Name
            fields.append((fr.get('Value') or fr.get('Name'), fr.get('Type'), parse_value(fr)))
        this = _prim(ps.get('ThisItem')).lower() == 'true'
        return {'k': 'update', 'this': this, 'list': _prim(ps.get('ListId')).strip('{}').lower(), 'fields': fields,
                'lookup_field': _prim(ps.get('LookupField')), 'lookup_value': parse_value(ps.get('LookupFieldValue'))}
    if t == 'SPSetVariableAdapter':
        var = ps['VariableName'].find('Variable')
        return {'k': 'setvar', 'var': var.get('Name'), 'vtype': var.get('Type'), 'value': parse_value(ps.get('Value'))}
    if t == 'NWDelayForAdapter':
        mins = 0
        for unit, f in (('Years', 525600), ('Months', 43200), ('Days', 1440), ('Hours', 60), ('Minutes', 1)):
            try:
                mins += int(_prim(ps.get(unit), '0') or 0) * f
            except ValueError:
                pass
        return {'k': 'delay', 'minutes': mins}
    if t == 'NWQueryListAdapter':
        caml = _prim(ps.get('Query'))
        q = ET.fromstring(caml)
        lst = q.find('Lists/List')
        return {'k': 'query', 'list_title': lst.get('Title'), 'list_id': (lst.get('ID') or '').strip('{}').lower(),
                'caml': caml, 'out': ps['Output'].find('Variable').get('Name'),
                'view_fields': [f.get('Name') for f in q.iter('FieldRef') if q.find('ViewFields') is not None and f in list(q.find('ViewFields'))],
                'where': q.find('Where')}
    if t == 'NWCollectionAdapter':
        return {'k': 'collection', 'op': _prim(ps.get('Operation')),
                'target': ps['Target'].find('Variable').get('Name'),
                'out': ps['Output'].find('Variable').get('Name'),
                'delim': _prim(ps.get('JoinDelimiter'))}
    if t == 'NWForEachLoopAdapter':
        return {'k': 'foreach', 'target': ps['Target'].find('Variable').get('Name'),
                'value': ps['Value'].find('Variable').get('Name'), 'body': _seq(kids)}
    if t == 'NWStartWorkflow2Adapter':
        return {'k': 'startwf', 'name': _prim(ps.get('AssociationId')),
                'wait': _prim(ps.get('WaitForComplete')).lower() == 'true'}
    if t == 'NWCommitAdapter':
        return None
    if t == 'NWWorkflowVariablesAdapter':
        return None
    return {'k': 'unknown', 'type': t, 'info': cu}


_START_OPS = {'Equal': 'Equal', 'NotEqual': 'NotEqual', 'GreaterThan': 'GreaterThan', 'LessThan': 'LessThan',
              'GreaterThanOrEqual': 'GreaterThanOrEqual', 'LessThanOrEqual': 'LessThanOrEqual',
              'Contains': 'Contains', 'IsEmpty': 'IsEmpty', 'NotIsEmpty': 'NotIsEmpty', 'Changed': 'Changed'}


def _start_operand(op, source_fields=None):
    if op is None:
        return {'v': 'tpl', 'parts': []}
    if op.get('Type') == 'Field':
        return {'v': 'field', 'field': op.findtext('Value'), 'ftype': None,
                'previous': (op.findtext('PreviousValue') or '').lower() == 'true'}
    return parse_template(op.findtext('Value'))


def _start_conditions(el):
    """Bedingter Start (AutoStartCondition) in Bedingung umwandeln."""
    if el is None:
        return None
    result = None
    for c in el:
        cond = {'c': 'cmp', 'op': _START_OPS.get(c.findtext('Compare'), c.findtext('Compare')),
                'left': _start_operand(c.find('Operand1')), 'right': _start_operand(c.find('Operand2'))}
        if result is None:
            result = cond
        else:
            result = {'c': 'and' if (c.get('Operator') or 'And').lower() == 'and' else 'or', 'l': result, 'r': cond}
    return result


def parse_nwf(path):
    """Gibt (meta, modell) zurück."""
    outer, wf = load_nwf(path)
    acts = wf.find('Configurations/ActionConfigs').findall('NWActionConfig')
    meta = {'title': wf.findtext('Title'), 'description': wf.findtext('Description') or '',
            'variables': [], 'source_type': 'Nintex'}
    body = []
    for a in acts:
        if _short_type(a) == 'NWWorkflowVariablesAdapter':
            ps = _params(a)
            meta['start_manual'] = _prim(ps.get('StartManually')).lower() == 'true'
            meta['start_create'] = _prim(ps.get('StartOnCreate')).lower() == 'true'
            meta['start_change'] = _prim(ps.get('StartOnChange')).lower() == 'true'
            meta['category'] = _prim(ps.get('Category'))
            meta['uses_conditional_start'] = _prim(ps.get('UsesConditionalStart')).lower() == 'true'
            meta['start_create_condition'] = _start_conditions(a.find('StartOnCreateConditions')) \
                if _prim(ps.get('StartOnCreateCondition')).lower() == 'true' else None
            meta['start_change_condition'] = _start_conditions(a.find('StartOnChangeConditions')) \
                if _prim(ps.get('StartOnChangeCondition')).lower() == 'true' else None
            for v in a.find('WorkflowVariables') if a.find('WorkflowVariables') is not None else []:
                meta['variables'].append({'name': v.get('Name'), 'type': v.get('Type'),
                                          'default': v.get('DefaultValue') or '', 'initiate': v.get('Initiate') == 'true'})
            continue
        body.append(parse_action(a))
    # Listen-Referenzen (Feldnamen/Typen der Quellliste)
    fields = {}
    for lr in outer.iter('ListReference'):
        if (lr.findtext('IsSourceList') or '').lower() == 'true':
            for fr in lr.iter('FieldReference'):
                fields[fr.findtext('InternalName')] = {'display': fr.findtext('DisplayName'), 'type': fr.findtext('FieldType')}
    meta['source_fields'] = fields
    return meta, _seq(body)
