# -*- coding: utf-8 -*-
"""
Erzeugt aus dem SharePoint-2016-Workflowexport (quelle/WFExport.zip) die Power-Platform-Solution.

Aufruf (aus dem Repository-Stamm):
    python werkzeuge/build.py

Ergebnis:
    solution/<UniqueName>/                  entpackte Solution (zum Nachvollziehen, für Git-Vergleiche)
    solution/<UniqueName>_<Version>.zip     importierbare, nicht verwaltete Solution
    deployment/deploymentSettings.vorlage.json
    konfiguration/webs.json, konfiguration/empfaenger-konten.json
    dokumentation/Flow-Uebersicht.md, dokumentation/flows/*.md
"""

import io
import json
import os
import re
import shutil
import sys
import tempfile
import uuid
import zipfile
from collections import OrderedDict

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
ROOT = os.path.dirname(HIER)

from nintex_parser import parse_nwf                      # noqa: E402
from spd2010_parser import parse_xoml                    # noqa: E402
from zwischenmodell import walk, pseudo                  # noqa: E402
from flow_generator import FlowContext, FlowGenerator    # noqa: E402
from solution_builder import write_solution              # noqa: E402
import benachrichtigung                                  # noqa: E402

NS = uuid.UUID('6f1c5a0e-2b51-4d0c-9a57-4b53424621a1')   # fester Namensraum -> stabile GUIDs bei jedem Build
UML = str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'Ä': 'Ae', 'Ö': 'Oe', 'Ü': 'Ue', 'ß': 'ss'})


# ---------------------------------------------------------------------- Hilfen

def slug(text, maxlen=60):
    t = (text or '').translate(UML)
    t = re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')
    return t[:maxlen].strip('_') or 'X'


def param_label(text):
    return re.sub(r'[^\w \-\.äöüÄÖÜß]', '-', text)


def load_json(path):
    with open(path, encoding='utf-8-sig') as f:
        return json.load(f)


def extract_export(zip_path, ziel):
    """Neuesten gültigen Exportlauf (meiste Workflows) aus dem Export-ZIP entpacken."""
    outer = zipfile.ZipFile(zip_path)
    best = None
    for name in outer.namelist():
        if not name.lower().endswith('.zip'):
            continue
        inner = zipfile.ZipFile(io.BytesIO(outer.read(name)))
        try:
            info = json.loads(inner.read('ExportInfo.json').decode('utf-8-sig'))
        except KeyError:
            continue
        key = (info.get('WorkflowCount') or 0, info.get('ExportedAt') or '')
        if best is None or key > best[0]:
            best = (key, name, inner, info)
    if best is None:
        raise SystemExit('Kein gültiger Exportlauf im ZIP gefunden.')
    _, name, inner, info = best
    ziel_abs = os.path.abspath(ziel)
    for zi in inner.infolist():
        rel = zi.filename.replace('\\', '/')
        if rel.endswith('/'):
            continue
        p = os.path.abspath(os.path.join(ziel_abs, rel))
        if not p.startswith(ziel_abs + os.sep):
            raise SystemExit('Unzulässiger Pfad im Export: %s' % rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(inner.read(zi))
    return name, info


def list_fields(list_dir):
    """Felder einer Liste: interner Name -> {type, format, display}; plus Kopfdaten."""
    schema = load_json(os.path.join(list_dir, 'ListSchema.json'))
    formats = {}
    groups = set()
    sx = os.path.join(list_dir, 'SchemaXml.xml')
    if os.path.exists(sx):
        xml = open(sx, encoding='utf-8-sig').read()
        for m in re.finditer(r'<Field\s[^>]*>', xml):
            tag = m.group(0)
            n = re.search(r'\sName="([^"]+)"', tag)
            fm = re.search(r'\sFormat="([^"]+)"', tag)
            um = re.search(r'\sUserSelectionMode="([^"]+)"', tag)
            if n and fm:
                formats[n.group(1)] = fm.group(1)
            if n and um and um.group(1) in ('PeopleAndGroups', '1'):
                groups.add(n.group(1))
    fields = {}
    for f in schema['Fields']:
        t = f['Type']
        if f.get('AllowMultipleValues'):
            t = {'User': 'UserMulti', 'Lookup': 'LookupMulti'}.get(t, t)
        if t == 'Calculated':
            t = 'Text'
        fields[f['InternalName']] = {'type': t, 'format': formats.get(f['InternalName']), 'display': f['Title'],
                                     'choices': f.get('Choices'), 'groups': f['InternalName'] in groups}
    return schema, fields


def count_actions(actions, depth=1, stats=None):
    stats = stats if stats is not None else {'count': 0, 'depth': 0, 'switch_cases': 0}
    stats['depth'] = max(stats['depth'], depth)
    for a in actions.values():
        stats['count'] += 1
        if a.get('actions'):
            count_actions(a['actions'], depth + 1, stats)
        if a.get('else', {}).get('actions'):
            count_actions(a['else']['actions'], depth + 1, stats)
        if a.get('type') == 'Switch':
            stats['switch_cases'] = max(stats['switch_cases'], len(a['cases']))
            for c in a['cases'].values():
                count_actions(c['actions'], depth + 1, stats)
            count_actions(a.get('default', {}).get('actions', {}), depth + 1, stats)
    return stats


def collect_names(actions, out):
    for n, a in actions.items():
        out.append(n)
        collect_names(a.get('actions', {}), out)
        collect_names(a.get('else', {}).get('actions', {}), out)
        for c in a.get('cases', {}).values():
            collect_names(c['actions'], out)
        collect_names(a.get('default', {}).get('actions', {}), out)
    return out


# ---------------------------------------------------------------------- Hauptablauf

def main():
    cfg = load_json(os.path.join(ROOT, 'konfiguration', 'solution.json'))
    prefix = cfg['publisher']['prefix']
    flow_prefix = cfg.get('flowNamePraefix', 'BS-BF')

    tmp = tempfile.mkdtemp(prefix='bsbf_export_')
    try:
        run_name, info = extract_export(os.path.join(ROOT, 'quelle', 'WFExport.zip'), tmp)
        build(cfg, prefix, flow_prefix, tmp, run_name, info)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build(cfg, prefix, flow_prefix, exp, run_name, info):
    inv = load_json(os.path.join(exp, 'Inventory.json'))
    site_url = info['SiteCollectionUrl'].rstrip('/')
    site_low = site_url.lower()

    def web_rel(url):
        u = url.rstrip('/')
        if u.lower() == site_low:
            return ''
        return u[len(site_low) + 1:] if u.lower().startswith(site_low + '/') else u

    # Alle Listen aller Webs (für Abfragen/Querverweise)
    all_lists = {}
    webs_dir = os.path.join(exp, 'Webs')
    for web in sorted(os.listdir(webs_dir)):
        wi = load_json(os.path.join(webs_dir, web, 'WebInfo.json'))
        ld = os.path.join(webs_dir, web, 'Lists')
        if not os.path.isdir(ld):
            continue
        for lst in sorted(os.listdir(ld)):
            if not os.path.exists(os.path.join(ld, lst, 'ListSchema.json')):
                continue
            schema, fields = list_fields(os.path.join(ld, lst))
            all_lists[schema['Id'].lower()] = {'title': schema['Title'], 'fields': fields, 'schema': schema,
                                               'web': web_rel(wi['Url']), 'folder': web}

    # ------------------------------------------------------------ Umgebungsvariablen
    envvars = OrderedDict()

    def ev(schema, display, typ, description, default=None, flow_default=None, required=False):
        if schema not in envvars:
            pname = '%s (%s)' % (param_label(display), schema)
            if flow_default is None:
                flow_default = default if default is not None else ''
            envvars[schema] = {'schema': schema, 'displayName': display, 'type': typ, 'description': description,
                               'default': default, 'param': pname, 'required': required,
                               'flow_type': {'String': 'String', 'JSON': 'Object'}[typ], 'flow_default': flow_default}
        return envvars[schema]['param']

    g = {
        'sitecoll': ev(prefix + '_SiteCollectionUrl', 'BS-BF SiteCollection-URL', 'String',
                       'Adresse der Websitesammlung BS-BF in SharePoint Online, z. B. https://<tenant>.sharepoint.com/sites/BS-BF '
                       '(ohne abschließenden Schrägstrich). Ersetzt in Mailtexten Links auf ' + site_url + '.', required=True),
        'map': None,
        'fallback': ev(prefix + '_Ersatzempfaenger', 'BS-BF Ersatzempfänger', 'String',
                       'E-Mail-Adresse(n), durch ; getrennt. Erhält Mails, deren Empfängerliste nach der Umsetzung leer wäre '
                       '(z. B. Konto in der Empfängerzuordnung ohne Adresse).'),
        'error': ev(prefix + '_FehlerEmpfaenger', 'BS-BF Fehler-Empfänger', 'String',
                    'E-Mail-Adresse(n), durch ; getrennt. Erhalten über den Flow „Fehlerbenachrichtigung“ eine Mail zu jedem neuen '
                    'Eintrag im Fehlerprotokoll; die einzelnen Flows senden nur dann direkt, wenn das Schreiben ins Protokoll '
                    'scheitert. Leer = keine Fehlermails.'),
        'errlog': ev(prefix + '_FehlerprotokollListe', 'BS-BF Fehlerprotokoll-Liste', 'String',
                     'Titel oder GUID der Liste in der Stamm-Websitesammlung (bsbf_SiteCollectionUrl), in die jeder Flow bei einem '
                     'Fehler einen Eintrag schreibt (Flow, Fehlermeldung, Link zur Ausführung). Anlegen mit '
                     'skripte/New-BSBFFehlerprotokollListe.ps1.', default='Flow-Fehlerprotokoll'),
        'test': ev(prefix + '_TestmodusEmpfaenger', 'BS-BF Testmodus-Empfänger', 'String',
                   'Testmodus: Ist hier eine Adresse eingetragen, gehen ALLE Mails nur an diese Adresse (ohne Cc/Bcc, Betreff mit [TEST], '
                   'echte Empfänger stehen im Mailtext). Für den Echtbetrieb leer lassen.'),
        'service': ev(prefix + '_DienstkontoEMail', 'BS-BF Dienstkonto E-Mail', 'String',
                      'E-Mail-Adresse des Kontos, mit dem die SharePoint-Verbindung der Flows läuft. Änderungen dieses Kontos '
                      'lösen die Änderungs-Flows nicht erneut aus (Schleifenschutz). Unbedingt setzen!', required=True),
    }

    # ------------------------------------------------------------ Workflows einlesen
    entries = []
    accounts, groups = set(), set()
    kundenstatus = (cfg.get('kundenauswahl') or {}).get('status') or {}
    entfallen, ohne_status, gesehen = [], [], set()
    for item in inv:
        if item.get('ExportStatus') != 'OK':
            continue
        rel = web_rel(item['WebUrl'])
        key = '%s | %s | %s | %s' % (flow_prefix, rel or '(Stammweb)', item.get('ListTitle') or 'Website-Workflow',
                                     item['WorkflowName'])
        gesehen.add(key)
        st = kundenstatus.get(key)
        if kundenstatus and st is None:
            ohne_status.append(key)
        if st == 'entfällt':
            entfallen.append(key)
            continue
        path = os.path.join(exp, item['ExportFile'].replace('\\', '/'))
        if item['Type'] == 'Nintex':
            meta, model = parse_nwf(path)
        elif item['Type'] == 'SPD2010':
            meta, model = parse_xoml(path, os.path.basename(path))
        else:
            print('Übersprungen (Typ %s): %s' % (item['Type'], item['WorkflowName']))
            continue
        entries.append({'inv': item, 'web': rel, 'meta': meta, 'model': model, 'path': path, 'status': st or 'ohne Angabe'})
        for n in walk(model):
            if n['k'] == 'mail':
                for r in n['to'] + n['cc'] + n['bcc']:
                    if r['r'] == 'user':
                        accounts.add(r['account'].lower())
                    elif r['r'] == 'group':
                        groups.add(r['name'])

    g['map'] = ev(prefix + '_EmpfaengerZuordnung', 'BS-BF Empfängerzuordnung', 'JSON',
                  'JSON-Objekt: Windows-Konto aus SharePoint 2016 (klein geschrieben, z. B. buero\\\\g123456) -> E-Mail-Adresse(n). '
                  'Wird mit skripte/Fill-EmpfaengerZuordnung.ps1 aus dem Active Directory befüllt.',
                  default=json.dumps({a: '' for a in sorted(accounts)}, ensure_ascii=False, indent=1),
                  flow_default={a: '' for a in sorted(accounts)})

    webs_cfg = OrderedDict()
    ansichten = OrderedDict()
    flows, reports, ueber = [], [], []
    names_seen = set()
    for e in sorted(entries, key=lambda x: (x['web'].lower(), (x['inv']['ListTitle'] or '').lower(), x['inv']['WorkflowName'].lower())):
        item, meta, model, rel = e['inv'], e['meta'], e['model'], e['web']
        web_label = rel or '(Stammweb)'
        web_schema = '%s_Web_%s' % (prefix, slug(rel) if rel else 'Stamm')
        p_site = ev(web_schema, 'BS-BF Web %s URL' % web_label, 'String',
                    'Vollständige URL des Unterwebs %s in SharePoint Online, z. B. https://<tenant>.sharepoint.com/sites/BS-BF/%s' % (
                        web_label, rel), required=True)
        webs_cfg[web_schema] = rel

        # Liste
        list_title = item.get('ListTitle') or None
        list_id, fields, is_library, required = '', {}, False, []
        if list_title:
            match = [(lid, l) for lid, l in all_lists.items() if l['web'].lower() == rel.lower() and l['title'] == list_title]
            if match:
                list_id, l = match[0]
                fields = dict(l['fields'])
                is_library = l['schema'].get('BaseType') == 'DocumentLibrary'
                for f in l['schema']['Fields']:
                    if f['Required'] and not f['ReadOnly'] and not f['Hidden'] and f['Type'] != 'File':
                        required.append((f['InternalName'], fields[f['InternalName']]['type']))
            for fname, fi in (meta.get('source_fields') or {}).items():
                if fname not in fields:
                    fields[fname] = {'type': fi['type'], 'format': None, 'display': fi['display']}

        def list_param(title, web=rel):
            return ev('%s_Liste_%s_%s' % (prefix, slug(web, 30) if web else 'Stamm', slug(title, 40)),
                      'BS-BF Liste %s - %s' % (web or '(Stammweb)', title), 'String',
                      'Titel oder GUID der Liste „%s“ im Web %s (SharePoint Online). Standard: Titel wie in SharePoint 2016.' % (
                          title, web or '(Stammweb)'), default=title)

        p_list = list_param(list_title) if list_title else None
        p_view = None
        if list_title and list_id and lookup_joins(all_lists[list_id]['schema']) > 12:
            p_view = ev('%s_Ansicht_%s_%s' % (prefix, slug(rel, 30) if rel else 'Stamm', slug(list_title, 40)),
                        'BS-BF Ansicht %s - %s' % (web_label, list_title), 'String',
                        'Platzhalter', required=True)
        other = {}
        unbekannt = []
        for n in walk(model):
            ids = []
            if n['k'] == 'query':
                ids.append((n['list_id'], n.get('list_title')))
            for v in _values(n):
                if v.get('v') == 'cross':
                    ids.append((v['list_id'], None))
            for lid, ltitle in ids:
                if not lid or lid == list_id or lid in other:
                    continue
                if lid in all_lists:
                    ol = all_lists[lid]
                    other[lid] = {'title': ol['title'], 'fields': ol['fields'], 'param': list_param(ol['title'], ol['web'])}
                else:
                    # Liste ohne Workflow – nicht im Export, liegt laut Nintex im selben Web
                    t = ltitle or lid
                    other[lid] = {'title': t, 'fields': {}, 'param': list_param(t)}
                    unbekannt.append(t)

        # Auslöser
        trig, hinweise = determine_trigger(item, meta)
        for t in unbekannt:
            hinweise.append('Liste „%s“ ist nicht im Export enthalten (kein Workflow) – angenommen im selben Web; '
                            'Feldtypen unbekannt, Umgebungsvariable prüfen.' % t)
        start_change = meta.get('start_change_condition') if trig in ('change', 'both') else None
        start_create = meta.get('start_create_condition') if trig in ('create', 'both') else None

        wf_name = item['WorkflowName']
        flow_name = '%s | %s | %s | %s' % (flow_prefix, web_label, list_title or 'Website-Workflow', wf_name)
        if flow_name in names_seen:
            raise SystemExit('Doppelter Flowname: ' + flow_name)
        names_seen.add(flow_name)

        def resolve(name, _rel=rel, _list=list_title):
            for o in entries:
                if o['web'] == _rel and o['inv']['ListTitle'] == _list and o['inv']['WorkflowName'] == name:
                    return o['meta'], o['model']
            return None

        gen_cfg = dict(cfg)
        gen_cfg['_envvars_by_param'] = {v['param']: v for v in envvars.values()}
        ctx = FlowContext(
            flow_name=flow_name, source_type=item['Type'], source_name=wf_name, web_path=rel,
            list_title=list_title, list_id=list_id, is_library=is_library, fields=fields, other_lists=other,
            p_site=p_site, p_list=p_list, p_map=g['map'], p_test=g['test'], p_error=g['error'], p_errlog=g['errlog'],
            p_fallback=g['fallback'], p_service=g['service'], p_sitecoll=g['sitecoll'],
            trigger=trig, start_change_condition=start_change, start_create_condition=start_create,
            variables=meta.get('variables', []), config=gen_cfg, resolve_workflow=resolve,
            old_urls=cfg.get('alteSiteUrls', [site_url]), schedule=cfg.get('zeitplanWebsiteWorkflow'),
            required_fields=required, p_view=p_view)
        gen = FlowGenerator(ctx)
        definition = gen.build(model)
        # Parameter nachtragen (Generator hat nur genutzte Variablen registriert)
        gen_cfg['_envvars_by_param'] = {v['param']: v for v in envvars.values()}
        definition['parameters'] = gen.parameters_block()
        notizen = cap_descriptions(definition)

        if p_view:
            schema_v = [k for k, v in envvars.items() if v['param'] == p_view][0]
            # Beschreibung im Flow kurz halten; die vollständige Spaltenliste steht in der Umgebungsvariable
            if p_view in definition['parameters']:
                definition['parameters'][p_view]['metadata']['description'] = (
                    'GUID einer Ansicht der Liste „%s“ (Web %s) mit den benötigten Spalten – Spaltenliste siehe '
                    'Beschreibung der Umgebungsvariable %s bzw. dokumentation/Ansichten.md.' % (list_title, web_label, schema_v))
            system = {'ID', 'Title', 'Created', 'Modified', 'Editor', 'Author', 'Attachments'}
            fehlend = sorted(f for f in set(gen.used_fields) if f not in fields and f not in system)
            if fehlend:
                hinweise.append('Felder aus dem Original, die es in der Liste nicht gibt (bleiben leer, nicht in der Ansicht): '
                                + ', '.join(fehlend))
            spalten = sorted({f for f in set(gen.used_fields) if f in fields or f in system} |
                             {f for f, _ in required} | written_fields(model) |
                             {'ID', 'Title', 'Created', 'Modified', 'Editor'})
            ansichten.setdefault(schema_v, {'liste': list_title, 'web': web_label, 'spalten': set()})['spalten'] |= set(spalten)
            alle = sorted(ansichten[schema_v]['spalten'])
            envvars[schema_v]['description'] = (
                'GUID einer Ansicht der Liste „%s“ (Web %s), die nur die von den Flows benötigten Spalten enthält. Pflicht: '
                'Die Liste hat mehr als 12 Nachschlage-/Personenspalten (Grenze in SharePoint Online), ohne Ansicht scheitern '
                'Auslöser und „Element aktualisieren“. Spalten (interne Namen): %s' % (list_title, web_label, ', '.join(alle)))[:2000]
            notes_extra = ['Liste mit mehr als 12 Nachschlagespalten: Auslöser und Aktualisierung sind über die Ansicht '
                           '(Umgebungsvariable %s) auf die benötigten Spalten begrenzt.' % schema_v]
        else:
            notes_extra = []
        conn = {}
        text = json.dumps(definition)
        if 'shared_sharepointonline' in text:
            conn['shared_sharepointonline'] = {'runtimeSource': 'embedded', 'connection': {
                'connectionReferenceLogicalName': prefix + '_SharePointOnline'}, 'api': {'name': 'shared_sharepointonline'}}
        if 'shared_office365' in text:
            conn['shared_office365'] = {'runtimeSource': 'embedded', 'connection': {
                'connectionReferenceLogicalName': prefix + '_Office365Outlook'}, 'api': {'name': 'shared_office365'}}
        flow_json = {'properties': {'connectionReferences': conn, 'definition': definition, 'templateName': ''},
                     'schemaVersion': '1.0.0.0'}

        fid = str(uuid.uuid5(NS, 'flow|%s|%s|%s' % (rel.lower(), (list_title or '').lower(), wf_name.lower())))
        file_name = '%s-%s.json' % (slug(flow_name.replace('|', ' '), 60).replace('_', ''), fid.upper())
        trig_text = {'create': 'beim Erstellen', 'change': 'beim Ändern', 'both': 'beim Erstellen und Ändern',
                     'manual': 'manuell (Element-ID)', 'schedule': 'nach Zeitplan'}[trig]
        description = ('Umgesetzt aus %s-Workflow „%s“ (%s, Web /%s, SharePoint 2016). Start: %s. %s' % (
            'Nintex' if item['Type'] == 'Nintex' else 'SharePoint-Designer-2010', wf_name,
            ('Liste „%s“' % list_title) if list_title else 'Website-Workflow', rel, trig_text,
            ('Ursprüngliche Beschreibung: ' + meta['description'].strip()) if meta.get('description', '').strip() else '')).strip()
        stats = count_actions(definition['actions'])
        stats['count'] += 1  # Auslöser
        flows.append({'id': fid, 'name': flow_name, 'description': description, 'file': file_name, 'json': flow_json})

        if gen.required_filled:
            gen.notes.append('Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben '
                             '(Vorgabe des SharePoint-Connectors): %s.' % ', '.join(sorted(gen.required_filled)))
        notes = list(dict.fromkeys(hinweise + notes_extra + gen.notes))
        if stats['count'] > 500:
            notes.append('ACHTUNG: %d Aktionen – über der Grenze von 500 Aktionen je Flow.' % stats['count'])
        if stats['depth'] > 8:
            notes.append('ACHTUNG: Verschachtelungstiefe %d – über der Grenze von 8.' % stats['depth'])
        ueber.append({'name': flow_name, 'web': web_label, 'status': e['status'], 'liste': list_title or '–', 'quelle': item['Type'],
                      'wf': wf_name, 'start': trig_text, 'aktionen': stats['count'], 'tiefe': stats['depth'],
                      'hinweise': len(notes), 'datei': slug(flow_name.replace('|', ' '), 90) + '.md',
                      'id': fid, 'notes': notes, 'pseudo': '\n'.join(pseudo(model)), 'notizen': notizen,
                      'aktionsnamen': collect_names(definition['actions'], [])})

    # ------------------------------------------------------------ Solution schreiben
    connrefs = [
        {'logicalName': prefix + '_SharePointOnline', 'displayName': 'BS-BF SharePoint',
         'connectorId': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'},
        {'logicalName': prefix + '_Office365Outlook', 'displayName': 'BS-BF Office 365 Outlook',
         'connectorId': '/providers/Microsoft.PowerApps/apis/shared_office365'},
    ]
    # ------------------------------------------------------------ Zusatz-Flow: Fehlerbenachrichtigung
    if cfg.get('fehlerbenachrichtigung', True):
        by_param = {v['param']: v for v in envvars.values()}
        pb = {'$connections': {'defaultValue': {}, 'type': 'Object'},
              '$authentication': {'defaultValue': {}, 'type': 'SecureObject'}}
        for pn in (g['sitecoll'], g['errlog'], g['error'], g['service']):
            v = by_param[pn]
            pb[pn] = {'defaultValue': v['flow_default'], 'type': v['flow_type'],
                      'metadata': {'schemaName': v['schema'], 'description': v['description']}}
        intervall = int(cfg.get('fehlerbenachrichtigungIntervallMinuten', 15))
        definition = benachrichtigung.definition(g['sitecoll'], g['errlog'], g['error'], g['service'],
                                                 cfg.get('zeitzone', 'W. Europe Standard Time'), intervall, pb)
        notizen_zusatz = cap_descriptions(definition)
        flow_name = '%s | (Stammweb) | Flow-Fehlerprotokoll | Fehlerbenachrichtigung' % flow_prefix
        conn = {'shared_sharepointonline': {'runtimeSource': 'embedded', 'connection': {
                    'connectionReferenceLogicalName': prefix + '_SharePointOnline'}, 'api': {'name': 'shared_sharepointonline'}},
                'shared_office365': {'runtimeSource': 'embedded', 'connection': {
                    'connectionReferenceLogicalName': prefix + '_Office365Outlook'}, 'api': {'name': 'shared_office365'}}}
        fid = str(uuid.uuid5(NS, 'flow|zusatz|fehlerbenachrichtigung'))
        file_name = '%s-%s.json' % (slug(flow_name.replace('|', ' '), 60).replace('_', ''), fid.upper())
        flows.append({'id': fid, 'name': flow_name, 'file': file_name,
                      'description': 'Zusätzlicher Flow (kein Gegenstück in SharePoint 2016): verständigt alle %d Minuten die '
                                     'Empfänger aus bsbf_FehlerEmpfaenger über neue Einträge in der Fehlerprotokoll-Liste '
                                     '(eine Sammelmail je Lauf).' % intervall,
                      'json': {'properties': {'connectionReferences': conn, 'definition': definition, 'templateName': ''},
                               'schemaVersion': '1.0.0.0'}})
        stats = count_actions(definition['actions'])
        ueber.append({'name': flow_name, 'web': '(Stammweb)', 'status': 'zusätzlich', 'liste': 'Flow-Fehlerprotokoll',
                      'quelle': 'neu', 'wf': 'Fehlerbenachrichtigung', 'start': 'nach Zeitplan (alle %d Minuten)' % intervall,
                      'aktionen': stats['count'], 'tiefe': stats['depth'], 'hinweise': 4, 'notizen': notizen_zusatz,
                      'datei': slug(flow_name.replace('|', ' '), 90) + '.md', 'id': fid,
                      'notes': ['Zusätzlicher Flow ohne Gegenstück in SharePoint 2016 (Kundenwunsch).',
                                'Sammelflow nach Zeitplan: eine Mail je Lauf (keine Mailflut bei Massenfehlern); läuft regelmäßig '
                                'und wird daher nicht wegen fehlender Auslöseraktivität abgeschaltet.',
                                'Inhalte nur für Einträge des Dienstkontos (bsbf_DienstkontoEMail); andere werden in der Mail '
                                'gezählt, nie still verworfen. Alle Werte HTML-maskiert, Links nur zu Power Automate bzw. zum '
                                'SharePoint-Host. Höchstens ein Lauf gleichzeitig.',
                                'Eigene Fehler: kurze Direktmail an bsbf_FehlerEmpfaenger (höchstens etwa einmal je Stunde), '
                                'bewusst kein Eintrag ins Fehlerprotokoll (sonst Endlosschleife). Scheitert er 14 Tage lang, '
                                'schaltet Power Automate ihn ab – Mitbesitzer mit gelesenem Postfach eintragen.'],
                      'pseudo': 'ALLE %d MINUTEN\n'
                                '  Einträge mit Benachrichtigt = Nein abrufen (höchstens %d)\n'
                                '  WENN Einträge vorhanden UND bsbf_FehlerEmpfaenger nicht leer\n'
                                '    SAMMELMAIL an bsbf_FehlerEmpfaenger: Tabelle der Einträge des Dienstkontos,\n'
                                '      Anzahl der Einträge anderer Konten\n'
                                '    danach alle abgerufenen Einträge: Benachrichtigt = Ja\n'
                                '  BEI FEHLER: Direktmail (höchstens etwa stündlich), Lauf fehlgeschlagen' % (intervall, benachrichtigung.MAX_EINTRAEGE),
                      'aktionsnamen': collect_names(definition['actions'], [])})

    # Nur Umgebungsvariablen, die ein enthaltener Flow tatsächlich verwendet
    alle_flows = json.dumps([f['json'] for f in flows], ensure_ascii=False)
    ev_list = [v for v in envvars.values() if v['param'] in alle_flows]
    ungenutzt = [v['schema'] for v in envvars.values() if v['param'] not in alle_flows]
    if ungenutzt:
        print('Nicht verwendete Umgebungsvariablen entfernt: ' + ', '.join(ungenutzt))
    webs_cfg = OrderedDict((k, v) for k, v in webs_cfg.items() if any(e['schema'] == k for e in ev_list))
    for k in entfallen:
        print('Entfällt laut Kundenauswahl: ' + k)
    # Kundenauswahl streng prüfen: ein Tippfehler in einem „entfällt“-Schlüssel würde den Flow sonst
    # stillschweigend wieder in die Solution bringen
    unbekannt = sorted(k for k in kundenstatus if k not in gesehen)
    for k in unbekannt:
        print('FEHLER: Kundenstatus ohne passenden Workflow im Export: ' + k)
    for k in ohne_status:
        print('FEHLER: Workflow ohne Kundenstatus: ' + k)
    if unbekannt or ohne_status:
        sys.exit('Abbruch: konfiguration/solution.json → kundenauswahl.status passt nicht zum Export (siehe oben).')
    version_tag = cfg['version'].replace('.', '_')
    sol_dir = os.path.join(ROOT, 'solution', cfg['uniqueName'])
    zip_path = os.path.join(ROOT, 'solution', '%s_%s.zip' % (cfg['uniqueName'], version_tag))
    for old in os.listdir(os.path.join(ROOT, 'solution')) if os.path.isdir(os.path.join(ROOT, 'solution')) else []:
        if old.endswith('.zip'):
            os.remove(os.path.join(ROOT, 'solution', old))
    write_solution(cfg, flows, ev_list, connrefs, sol_dir, zip_path)

    # ------------------------------------------------------------ Konfiguration für Skripte
    kdir = os.path.join(ROOT, 'konfiguration')
    with open(os.path.join(kdir, 'webs.json'), 'w', encoding='utf-8') as f:
        json.dump({'hinweis': 'Wird von werkzeuge/build.py erzeugt. Schemaname der Umgebungsvariable -> relativer Pfad des Unterwebs.',
                   'webs': webs_cfg}, f, ensure_ascii=False, indent=2)
    with open(os.path.join(kdir, 'empfaenger-konten.json'), 'w', encoding='utf-8') as f:
        json.dump({'hinweis': 'Wird von werkzeuge/build.py erzeugt. Konten und SharePoint-Gruppen, die in den Workflows als Empfänger vorkommen.',
                   'konten': sorted(accounts), 'sharepointGruppen': sorted(groups)}, f, ensure_ascii=False, indent=2)

    ddir = os.path.join(ROOT, 'deployment')
    os.makedirs(ddir, exist_ok=True)
    settings = {'EnvironmentVariables': [{'SchemaName': v['schema'], 'Value': ''} for v in ev_list],
                'ConnectionReferences': [{'LogicalName': c['logicalName'], 'ConnectionId': '', 'ConnectorId': c['connectorId']}
                                         for c in connrefs]}
    with open(os.path.join(ddir, 'deploymentSettings.vorlage.json'), 'w', encoding='utf-8') as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ddir, 'umgebungsvariablen.json'), 'w', encoding='utf-8') as f:
        json.dump([{k: v[k] for k in ('schema', 'displayName', 'type', 'description', 'default', 'required')} for v in ev_list],
                  f, ensure_ascii=False, indent=2)

    write_docs(ueber, run_name, info, ev_list, accounts, groups, cfg, entfallen)
    md = ['# Ansichten für Listen mit mehr als 12 Nachschlagespalten', '',
          'SharePoint Online erlaubt höchstens 12 Nachschlage- und Personenspalten je Abfrage. Für die folgenden Listen',
          'muss deshalb eine Ansicht angelegt werden, die nur die genannten Spalten enthält. Die GUID der Ansicht',
          'wird in die Umgebungsvariable eingetragen (Ansicht öffnen → in der URL `View={GUID}`).', '']
    if not ansichten:
        md.append('Keine Liste betroffen.')
    for schema_v, a in ansichten.items():
        md += ['## %s – %s' % (a['web'], a['liste']), '', 'Umgebungsvariable: `%s`' % schema_v, '',
               'Ansichtsname (Vorschlag): `Power Automate (nicht löschen)`', '', 'Spalten (interne Namen):', '']
        md += ['- `%s`' % c for c in sorted(a['spalten'])]
        md.append('')
    with open(os.path.join(ROOT, 'dokumentation', 'Ansichten.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    print('Solution: %s (%d Flows, %d Umgebungsvariablen)' % (os.path.relpath(zip_path, ROOT), len(flows), len(ev_list)))
    for u in ueber:
        print('%4d Aktionen  Tiefe %d  Hinweise %2d  %s' % (u['aktionen'], u['tiefe'], u['hinweise'], u['name']))


def _values(n):
    """Alle Werte eines Knotens (für die Suche nach Querverweisen)."""
    out = []
    k = n['k']
    if k in ('setvar', 'setfield'):
        out.append(n['value'])
    elif k == 'update':
        out.extend(v for _, _, v in n['fields'])
    elif k == 'if':
        stack = [n['cond']]
        while stack:
            c = stack.pop()
            if c.get('c') in ('and', 'or'):
                stack += [c['l'], c['r']]
            elif c.get('c') == 'cmp':
                out += [c['left'], c.get('right') or {}]
    return [v for v in out if v]


SYSTEM_LOOKUPS = {'FileRef', 'FileDirRef', 'FileLeafRef', 'ItemChildCount', 'FolderChildCount', 'AppAuthor', 'AppEditor',
                  'SharedWithUsers', 'SharedWithDetails', 'CheckoutUser', '_CheckinComment', 'ParentVersionString',
                  'ParentLeafName', 'ParticipantsPicker', 'Last_x0020_Modified', 'Created_x0020_Date', 'File_x0020_Type',
                  'SortBehavior', 'SyncClientId', 'ScopeId', 'ProgId', 'UniqueId', 'FSObjType', 'PermMask', 'MetaInfo',
                  'NumComments', 'LikedBy', 'Ratings'}


def lookup_joins(schema):
    """Anzahl der Nachschlage-/Personenspalten, die in SharePoint Online einen Join erzeugen (Grenze 12)."""
    n = 0
    for f in schema['Fields']:
        if f['Type'] not in ('Lookup', 'User', 'UserMulti', 'LookupMulti', 'TaxonomyFieldType', 'TaxonomyFieldTypeMulti'):
            continue
        if f['InternalName'] in SYSTEM_LOOKUPS:
            continue
        if f['Type'] == 'Lookup' and f.get('ReadOnly') and '_x003a_' in f['InternalName']:
            continue   # projiziertes Feld einer vorhandenen Nachschlagespalte
        n += 1
    return n


def written_fields(model):
    out = set()
    for n in walk(model):
        if n['k'] == 'setfield':
            out.add(n['field'])
        elif n['k'] == 'update' and n.get('this'):
            out |= {f for f, _, _ in n['fields']}
    return out


def determine_trigger(item, meta):
    """Startart aus Inventar (tatsächliche Zuordnung) und Nintex-Einstellungen bestimmen."""
    hinweise = []
    if item['Scope'] == 'Site':
        hinweise.append('Website-Workflow: Der Nintex-Zeitplan ist nicht im Export enthalten. Der Flow läuft nach dem '
                        'Zeitplan aus konfiguration/solution.json (zeitplanWebsiteWorkflow) – bitte prüfen.')
        return 'schedule', hinweise
    create, change, manual = item['AutoStartCreate'], item['AutoStartChange'], item['AllowManual']
    if item['Type'] == 'Nintex' and meta.get('uses_conditional_start'):
        # Nintex setzt bei bedingtem Start eigene Ereignisempfänger; die SharePoint-Zuordnung zeigt dann keinen Autostart.
        if (meta.get('start_create'), meta.get('start_change')) != (create, change):
            hinweise.append('Startoptionen laut Nintex-Workflow (bedingter Start) übernommen: Erstellen=%s, Ändern=%s '
                            '(SharePoint-Zuordnung: Erstellen=%s, Ändern=%s).' % (
                                meta.get('start_create'), meta.get('start_change'), create, change))
        create, change = meta.get('start_create'), meta.get('start_change')
    elif item['Type'] == 'Nintex' and (meta.get('start_create'), meta.get('start_change'), meta.get('start_manual')) != (create, change, manual):
        hinweise.append('Startoptionen der SharePoint-Zuordnung übernommen (Erstellen=%s, Ändern=%s, Manuell=%s); im '
                        'Nintex-Entwurf stand Erstellen=%s, Ändern=%s, Manuell=%s.' % (
                            create, change, manual, meta.get('start_create'), meta.get('start_change'), meta.get('start_manual')))
    if create and change:
        trig = 'both'
    elif create:
        trig = 'create'
    elif change:
        trig = 'change'
    else:
        trig = 'manual'
        if not manual:
            hinweise.append('Workflow hatte keine Startoption – als manueller Flow umgesetzt.')
    if manual and trig != 'manual':
        hinweise.append('Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen '
                        'Sofort-Flow für ausgewählte Elemente ergänzen).')
    return trig, hinweise


def write_docs(ueber, run_name, info, ev_list, accounts, groups, cfg, entfallen=()):
    ddir = os.path.join(ROOT, 'dokumentation')
    fdir = os.path.join(ddir, 'flows')
    if os.path.isdir(fdir):
        shutil.rmtree(fdir)
    os.makedirs(fdir)
    lines = ['# Flow-Übersicht', '',
             'Automatisch erzeugt von `werkzeuge/build.py` aus dem Export `%s` (%s, %s Workflows).' % (
                 os.path.basename(run_name), info.get('ExportedAt'), info.get('WorkflowCount')), '',
             '%d Flows in der Solution (Kundenauswahl, siehe `konfiguration/solution.json` → `kundenauswahl`).' % len(ueber), '',
             '| Flow | Kunde | Quelle | Start | Aktionen | Tiefe | Hinweise |', '|---|---|---|---|---:|---:|---:|']
    for u in ueber:
        lines.append('| [%s](flows/%s) | %s | %s | %s | %d | %d | %d |' % (
            u['name'].replace('|', '\\|'), u['datei'], u['status'], u['quelle'], u['start'], u['aktionen'], u['tiefe'], u['hinweise']))
    lines += ['', 'Grenzen in Power Automate: höchstens 500 Aktionen je Flow, Verschachtelungstiefe höchstens 8.', '']
    if entfallen:
        lines += ['## Nicht mehr benötigt (laut Kunde, nicht in der Solution)', '']
        lines += ['- %s' % k for k in sorted(entfallen)]
        lines.append('')
    with open(os.path.join(ddir, 'Flow-Uebersicht.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    for u in ueber:
        md = ['# %s' % u['name'], '',
              '| | |', '|---|---|',
              '| Unterweb | %s |' % u['web'], '| Liste | %s |' % u['liste'],
              '| Ursprung | %s-Workflow „%s“ |' % (u['quelle'], u['wf']),
              '| Kundenstatus | %s |' % u['status'], '| Start | %s |' % u['start'], '| Aktionen | %d |' % u['aktionen'], '| Flow-ID | `%s` |' % u['id'], '',
              '## Hinweise zur Umsetzung', '']
        md += ['- ' + n for n in u['notes']] or ['- keine']
        if u.get('notizen'):
            md += ['', '## Vollständige Notizen (im Flow auf %d Zeichen gekürzt)' % DESC_MAX, '']
            md += ['- **%s**: %s' % (n.replace('_', ' '), t.replace('|', '\\|')) for n, t in u['notizen']]
        md += ['', '## Ursprüngliche Logik (vereinfachte Darstellung)', '', '```', u['pseudo'], '```', '',
               '## Aktionen im Flow', '']
        md += ['- `%s`' % a for a in u['aktionsnamen']]
        with open(os.path.join(fdir, u['datei']), 'w', encoding='utf-8') as f:
            f.write('\n'.join(md) + '\n')


DESC_MAX = 256   # Microsoft-Grenze für „description“ von Auslöser und Aktionen


def cap_descriptions(definition):
    """Notizen auf DESC_MAX kürzen; liefert (Aktionsname, Volltext) der gekürzten für die Doku."""
    lang = []

    def walk(acts):
        for name, a in acts.items():
            d = a.get('description')
            if isinstance(d, str) and len(d) > DESC_MAX:
                lang.append((name, d))
                a['description'] = d[:DESC_MAX - 1].rstrip() + '…'
            walk(a.get('actions', {}))
            walk(a.get('else', {}).get('actions', {}))
            for case in a.get('cases', {}).values():
                walk(case.get('actions', {}))
            walk(a.get('default', {}).get('actions', {}))

    walk(definition.get('triggers', {}))
    walk(definition.get('actions', {}))
    return lang


if __name__ == '__main__':
    main()
