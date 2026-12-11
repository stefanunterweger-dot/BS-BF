# -*- coding: utf-8 -*-
"""Zusätzlicher Flow: Benachrichtigung über neue Einträge in der Fehlerprotokoll-Liste.

Kein Gegenstück in SharePoint 2016. Die Flows schreiben Fehler in die Liste bsbf_FehlerprotokollListe der
Stamm-Websitesammlung; dieser Flow verständigt die Empfänger aus bsbf_FehlerEmpfaenger.

Aufbau als Sammelflow nach Zeitplan (statt „Wenn ein Element erstellt wird“ je Eintrag):
* eine Mail je Lauf mit allen neuen Einträgen – keine Mailflut bei Massenfehlern,
* läuft regelmäßig – wird nicht wegen fehlender Auslöseraktivität (90 Tage) abgeschaltet,
* ein Eintrag gilt erst nach erfolgreichem Versand als benachrichtigt (Spalte Benachrichtigt) – scheitert der
  Versand, folgt er im nächsten Lauf,
* nur Einträge des Dienstkontos (bsbf_DienstkontoEMail) werden gemeldet, alle Werte werden HTML-maskiert und nur
  https-Adressen als Link ausgegeben (kein Phishing über manuell angelegte Einträge).
Er schreibt seine eigenen Fehler bewusst NICHT ins Protokoll (sonst Endlosschleife bei Mailfehlern).
"""

from flow_generator import SP_API, OL_API

MAX_EINTRAEGE = 100


def q(s):
    return "'" + s.replace("'", "''") + "'"


def esc(x):
    """HTML-maskierter Text (für Mailinhalt)."""
    return ("replace(replace(replace(string(coalesce(%s, '')), '&', '&amp;'), '<', '&lt;'), '>', '&gt;')" % x)


def link(x, label):
    """Link nur für https-Adressen, sonst maskierter Text."""
    return ("if(startsWith(toLower(string(coalesce(%s, ''))), 'https://'), concat('<a href=\"', replace(%s, '\"', '&quot;'), "
            "'\">%s</a>'), '')" % (x, esc(x), label))


def definition(p_sitecoll, p_errlog, p_err, p_service, tz, interval, params_block):
    par = lambda p: "parameters(%s)" % q(p)
    get_name = 'Neue_Fehlereinträge_abrufen'
    flt_name = 'Einträge_des_Dienstkontos_auswählen'
    sel_name = 'Tabellenzeilen_erstellen'
    mail_name = 'Fehlerbenachrichtigung_senden'
    loop_name = 'Für_jeden_Eintrag'
    patch_name = 'Eintrag_als_benachrichtigt_markieren'
    cond_name = 'Bedingung_-_neue_Einträge_und_Fehler-Empfänger_hinterlegt'
    cond2_name = 'Bedingung_-_Einträge_des_Dienstkontos_vorhanden'
    nl = "decodeUriComponent('%0A')"
    it = lambda f: "item()?[%s]" % q(f)
    td = '<td style="padding:4px 8px;border:1px solid #ccc;vertical-align:top">'
    zeit = "if(empty(%s), '', formatDateTime(convertFromUtc(%s, %s), 'dd.MM.yyyy HH:mm'))" % (it('Zeitpunkt'), it('Zeitpunkt'), q(tz))
    meldung = "replace(take(%s, 1500), %s, '<br>')" % (esc(it('Fehlermeldung')), nl)
    zeile = ("@concat('<tr>', '%(td)s', %(zeit)s, '</td>', '%(td)s', %(flow)s, '</td>', '%(td)s', %(web)s, '<br>', %(liste)s, '</td>', "
             "'%(td)s', %(meldung)s, '</td>', '%(td)s', %(l1)s, '<br>', %(l2)s, '<br>', %(l3)s, '</td>', '</tr>')" % {
                 'td': td, 'zeit': zeit, 'flow': esc(it('Title')), 'web': esc(it('Unterweb')), 'liste': esc(it('Liste')),
                 'meldung': meldung, 'l1': link(it('Ausfuehrung'), 'Ausführung'), 'l2': link(it('ElementLink'), 'Element'),
                 'l3': link(it('{Link}'), 'Protokolleintrag')})
    th = '<th style="padding:4px 8px;border:1px solid #ccc;text-align:left;background:#f2f2f2">'
    anzahl = "length(body(%s))" % q(flt_name)
    body = ('<p>@{%s} Flow-Fehler der Lösung BS-BF seit der letzten Benachrichtigung:</p>'
            '<table style="border-collapse:collapse;font-size:10pt"><tr>%sZeitpunkt</th>%sFlow</th>%sUnterweb / Liste</th>'
            '%sFehlermeldung</th>%sLinks</th></tr>@{join(body(%s), \'\')}</table>'
            '@{if(equals(length(body(%s)?[\'value\']), %d), \'<p><b>Es gibt weitere Einträge – sie folgen mit der nächsten '
            'Benachrichtigung.</b></p>\', \'\')}'
            '<p style="color:#666">Automatische Nachricht des Flows „Fehlerbenachrichtigung“. Empfänger: Umgebungsvariable '
            'bsbf_FehlerEmpfaenger. Bearbeitungsstatus bitte in der Liste pflegen.</p>'
            % (anzahl, th, th, th, th, th, q(sel_name), q(get_name), MAX_EINTRAEGE))

    sp = lambda op, params: {'type': 'OpenApiConnection',
                             'inputs': {'host': {'connectionName': 'shared_sharepointonline', 'operationId': op, 'apiId': SP_API},
                                        'parameters': params, 'authentication': "@parameters('$authentication')"}}
    get = sp('GetItems', {'dataset': '@' + par(p_sitecoll), 'table': '@' + par(p_errlog),
                          '$filter': 'Benachrichtigt eq 0', '$orderby': 'ID asc', '$top': MAX_EINTRAEGE})
    get['runAfter'] = {}
    get['description'] = 'Höchstens %d noch nicht gemeldete Einträge (Spalte Benachrichtigt, indiziert).' % MAX_EINTRAEGE
    flt = {'type': 'Query', 'runAfter': {},
           'inputs': {'from': "@body(%s)?['value']" % q(get_name),
                      'where': "@or(empty(%s), equals(toLower(string(item()?['Author']?['Email'])), toLower(%s)))"
                               % (par(p_service), par(p_service))},
           'description': 'Nur Einträge, die das Dienstkonto der Flows angelegt hat.'}
    sel = {'type': 'Select', 'runAfter': {},
           'inputs': {'from': "@body(%s)" % q(flt_name), 'select': zeile},
           'description': 'Eine Tabellenzeile je Eintrag; alle Werte HTML-maskiert, Links nur für https-Adressen.'}
    mail = {'type': 'OpenApiConnection', 'runAfter': {sel_name: ['Succeeded']},
            'inputs': {'host': {'connectionName': 'shared_office365', 'operationId': 'SendEmailV2', 'apiId': OL_API},
                       'parameters': {'emailMessage/To': '@' + par(p_err),
                                      'emailMessage/Subject': "Power Automate – @{%s} Fehler in Flows der Lösung BS-BF" % anzahl,
                                      'emailMessage/Body': body, 'emailMessage/Importance': 'High'},
                       'authentication': "@parameters('$authentication')"},
            'description': 'Empfänger: Umgebungsvariable bsbf_FehlerEmpfaenger (mehrere Adressen mit ; trennen).'}
    patch = sp('PatchItem', {'dataset': '@' + par(p_sitecoll), 'table': '@' + par(p_errlog),
                             'id': "@items(%s)?['ID']" % q(loop_name),
                             'item/Title': "@items(%s)?['Title']" % q(loop_name),
                             'item/Benachrichtigt': True})
    patch['runAfter'] = {}
    patch['description'] = 'Titel ist Pflichtfeld und wird unverändert mitgegeben.'
    loop = {'type': 'Foreach', 'foreach': "@body(%s)?['value']" % q(get_name),
            'runAfter': {cond2_name: ['Succeeded']},
            'actions': {patch_name: patch},
            'description': 'Alle abgerufenen Einträge als benachrichtigt markieren – erst nach erfolgreichem Versand. '
                           'Einträge anderer Konten werden ebenfalls markiert (nicht gemeldet).'}
    cond2 = {'type': 'If', 'runAfter': {flt_name: ['Succeeded']},
             'expression': {'and': [{'greater': ["@%s" % anzahl, 0]}]},
             'actions': {sel_name: sel, mail_name: mail}}
    actions = {
        get_name: get,
        cond_name: {
            'type': 'If', 'runAfter': {get_name: ['Succeeded']},
            'expression': {'and': [{'not': {'equals': ["@empty(%s)" % par(p_err), True]}},
                                   {'greater': ["@length(body(%s)?['value'])" % q(get_name), 0]}]},
            'actions': {flt_name: flt, cond2_name: cond2, loop_name: loop},
            'description': 'Ohne Empfänger bleibt alles unverändert (Einträge werden gemeldet, sobald Empfänger hinterlegt sind).'}}
    trig_name = 'Wiederholung_-_alle_%d_Minuten' % interval
    trig = {'type': 'Recurrence', 'recurrence': {'interval': interval, 'frequency': 'Minute'},
            'description': 'Sammelbenachrichtigung: eine Mail je Lauf mit allen neuen Einträgen.'}
    return {
        '$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
        'contentVersion': '1.0.0.0',
        'parameters': params_block,
        'triggers': {trig_name: trig},
        'actions': actions,
        'outputs': {}}
