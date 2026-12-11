# -*- coding: utf-8 -*-
"""Zusätzlicher Flow: Benachrichtigung über neue Einträge in der Fehlerprotokoll-Liste.

Kein Gegenstück in SharePoint 2016. Die Flows schreiben Fehler in die Liste bsbf_FehlerprotokollListe der
Stamm-Websitesammlung; dieser Flow verständigt die Empfänger aus bsbf_FehlerEmpfaenger.

Aufbau als Sammelflow nach Zeitplan (statt „Wenn ein Element erstellt wird“ je Eintrag):
* eine Mail je Lauf mit allen neuen Einträgen – keine Mailflut bei Massenfehlern,
* läuft regelmäßig – wird nicht wegen fehlender Auslöseraktivität (90 Tage) abgeschaltet,
* höchstens ein Lauf gleichzeitig – überlappende Läufe können nichts doppelt senden,
* ein Eintrag gilt erst nach erfolgreichem Versand als benachrichtigt (Spalte Benachrichtigt) – scheitert der
  Versand, folgt er im nächsten Lauf,
* Inhalte werden nur für Einträge des Dienstkontos (bsbf_DienstkontoEMail, Mail oder Anmeldename) angezeigt;
  Einträge anderer Konten werden nur gezählt (nie still verworfen). Alle Werte HTML-maskiert, Links nur mit
  erwartetem Ziel (Power Automate bzw. SharePoint-Host der Stamm-Websitesammlung),
* scheitert der Lauf selbst, geht eine kurze Mail direkt an bsbf_FehlerEmpfaenger – höchstens etwa einmal je
  Stunde, nie ins Protokoll (sonst Endlosschleife).
"""

from flow_generator import SP_API, OL_API

MAX_EINTRAEGE = 100


def q(s):
    return "'" + s.replace("'", "''") + "'"


def esc(x):
    """HTML-maskierter Text (für Mailinhalt)."""
    return ("replace(replace(replace(string(coalesce(%s, '')), '&', '&amp;'), '<', '&lt;'), '>', '&gt;')" % x)


def link(x, prefix, label):
    """Link nur, wenn die Adresse mit dem erwarteten Präfix beginnt, sonst nichts."""
    return ("if(startsWith(toLower(string(coalesce(%s, ''))), %s), concat('<a href=\"', replace(%s, '\"', '&quot;'), "
            "'\">%s</a>'), '')" % (x, prefix, esc(x), label))


def definition(p_sitecoll, p_errlog, p_err, p_service, tz, interval, params_block):
    if not (interval >= 60 and interval % 60 == 0 or interval < 60 and 60 % interval == 0):
        raise SystemExit('fehlerbenachrichtigungIntervallMinuten muss 60 teilen oder ein Vielfaches von 60 sein '
                         '(z. B. 5, 10, 15, 30, 60) – sonst stimmt die stündliche Drosselung der Fehlermail nicht.')
    par = lambda p: "parameters(%s)" % q(p)
    try_name = 'Versuch_-_Benachrichtigung'
    catch_name = 'Fehler_-_Behandlung'
    get_name = 'Neue_Fehlereinträge_abrufen'
    flt_name = 'Einträge_des_Dienstkontos_auswählen'
    sel_name = 'Tabellenzeilen_erstellen'
    mail_name = 'Fehlerbenachrichtigung_senden'
    loop_name = 'Für_jeden_Eintrag'
    patch_name = 'Eintrag_als_benachrichtigt_markieren'
    cond_name = 'Bedingung_-_neue_Einträge_und_Fehler-Empfänger_hinterlegt'
    nl = "decodeUriComponent('%0A')"
    it = lambda f: "item()?[%s]" % q(f)
    svc = "toLower(%s)" % par(p_service)
    pa_prefix = "'https://make.powerautomate.com/'"
    sp_prefix = "toLower(concat('https://', uriHost(%s), '/'))" % par(p_sitecoll)

    td = '<td style="padding:4px 8px;border:1px solid #ccc;vertical-align:top">'
    zeit = "if(empty(%s), '', formatDateTime(convertFromUtc(%s, %s), 'dd.MM.yyyy HH:mm'))" % (it('Zeitpunkt'), it('Zeitpunkt'), q(tz))
    meldung = "replace(take(%s, 1500), %s, '<br>')" % (esc(it('Fehlermeldung')), nl)
    zeile = ("@concat('<tr>', '%(td)s', %(zeit)s, '</td>', '%(td)s', %(flow)s, '</td>', '%(td)s', %(web)s, '<br>', %(liste)s, '</td>', "
             "'%(td)s', %(meldung)s, '</td>', '%(td)s', %(l1)s, '<br>', %(l2)s, '<br>', %(l3)s, '</td>', '</tr>')" % {
                 'td': td, 'zeit': zeit, 'flow': esc(it('Title')), 'web': esc(it('Unterweb')), 'liste': esc(it('Liste')),
                 'meldung': meldung, 'l1': link(it('Ausfuehrung'), pa_prefix, 'Ausführung'),
                 'l2': link(it('ElementLink'), sp_prefix, 'Element'), 'l3': link(it('{Link}'), sp_prefix, 'Protokolleintrag')})
    th = '<th style="padding:4px 8px;border:1px solid #ccc;text-align:left;background:#f2f2f2">'
    alle = "length(body(%s)?['value'])" % q(get_name)
    eigene = "length(body(%s))" % q(flt_name)
    fremd = "sub(%s, %s)" % (alle, eigene)
    tabelle = ('concat(\'<p>\', string(%(eigene)s), \' Flow-Fehler der Lösung BS-BF seit der letzten Benachrichtigung:</p>'
               '<table style="border-collapse:collapse;font-size:10pt"><tr>%(th)sZeitpunkt</th>%(th)sFlow</th>'
               '%(th)sUnterweb / Liste</th>%(th)sFehlermeldung</th>%(th)sLinks</th></tr>\', join(body(%(sel)s), \'\'), '
               '\'</table>\')' % {'eigene': eigene, 'th': th.replace("'", "''"), 'sel': q(sel_name)})
    body = ('@{if(greater(%(eigene)s, 0), %(tabelle)s, \'\')}'
            '@{if(greater(%(fremd)s, 0), concat(\'<p style="color:#b00"><b>\', string(%(fremd)s), \' Einträge stammen nicht vom '
            'Dienstkonto (bsbf_DienstkontoEMail = \', replace(replace(string(%(svcpar)s), \'<\', \'&lt;\'), \'>\', \'&gt;\'), '
            '\') und werden nicht angezeigt. Bitte in der Liste prüfen – bei vielen solchen Einträgen ist die Variable '
            'falsch gesetzt.</b></p>\'), \'\')}'
            '@{if(equals(%(alle)s, %(max)d), \'<p><b>Es gibt weitere Einträge – sie folgen mit der nächsten '
            'Benachrichtigung.</b></p>\', \'\')}'
            '<p style="color:#666">Automatische Nachricht des Flows „Fehlerbenachrichtigung“. Empfänger: Umgebungsvariable '
            'bsbf_FehlerEmpfaenger. Bearbeitungsstatus bitte in der Liste pflegen.</p>'
            % {'eigene': eigene, 'tabelle': tabelle, 'fremd': fremd, 'svcpar': par(p_service),
               'alle': alle, 'max': MAX_EINTRAEGE})

    sp = lambda op, params: {'type': 'OpenApiConnection',
                             'inputs': {'host': {'connectionName': 'shared_sharepointonline', 'operationId': op, 'apiId': SP_API},
                                        'parameters': params, 'authentication': "@parameters('$authentication')"}}
    get = sp('GetItems', {'dataset': '@' + par(p_sitecoll), 'table': '@' + par(p_errlog),
                          '$filter': 'Benachrichtigt eq 0', '$orderby': 'ID asc', '$top': MAX_EINTRAEGE})
    get['runAfter'] = {}
    get['description'] = 'Höchstens %d noch nicht gemeldete Einträge (Spalte Benachrichtigt, indiziert).' % MAX_EINTRAEGE
    flt = {'type': 'Query', 'runAfter': {},
           'inputs': {'from': "@body(%s)?['value']" % q(get_name),
                      'where': ("@or(empty(%s), equals(toLower(string(item()?['Author']?['Email'])), %s), "
                                "endsWith(toLower(string(item()?['Author']?['Claims'])), concat('|', %s)))"
                                % (par(p_service), svc, svc))},
           'description': 'Einträge des Dienstkontos (Mailadresse oder Anmeldename). Andere werden in der Mail nur gezählt.'}
    sel = {'type': 'Select', 'runAfter': {flt_name: ['Succeeded']},
           'inputs': {'from': "@body(%s)" % q(flt_name), 'select': zeile},
           'description': 'Eine Tabellenzeile je Eintrag; alle Werte HTML-maskiert, Links nur mit erwartetem Ziel.'}
    mail = {'type': 'OpenApiConnection', 'runAfter': {sel_name: ['Succeeded']},
            'inputs': {'host': {'connectionName': 'shared_office365', 'operationId': 'SendEmailV2', 'apiId': OL_API},
                       'parameters': {'emailMessage/To': '@' + par(p_err),
                                      'emailMessage/Subject': ("Power Automate – @{if(greater(%s, 0), concat(string(%s), ' Fehler in Flows "
                                                               "der Lösung BS-BF'), concat(string(%s), ' unbekannte Einträge im "
                                                               "Fehlerprotokoll BS-BF'))}" % (eigene, eigene, fremd)),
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
            'runAfter': {mail_name: ['Succeeded']},
            'actions': {patch_name: patch},
            'description': 'Alle abgerufenen Einträge als benachrichtigt markieren – erst nach erfolgreichem Versand.'}
    try_actions = {
        get_name: get,
        cond_name: {
            'type': 'If', 'runAfter': {get_name: ['Succeeded']},
            'expression': {'and': [{'not': {'equals': ["@empty(%s)" % par(p_err), True]}},
                                   {'greater': ["@%s" % alle, 0]}]},
            'actions': {flt_name: flt, sel_name: sel, mail_name: mail, loop_name: loop},
            'description': 'Ohne Empfänger bleibt alles unverändert (Einträge werden gemeldet, sobald Empfänger hinterlegt sind).'}}

    # Fehlerbehandlung: kurze Direktmail, gedrosselt auf etwa einmal je Stunde, kein Protokolleintrag
    run_link = ("concat('https://make.powerautomate.com/environments/', workflow()?['tags']?['environmentName'], "
                "'/flows/', workflow()?['name'], '/runs/', workflow()?['run']?['name'])")
    gescheitert_beim_markieren = "equals(actions(%s)?['status'], 'Failed')" % q(loop_name)
    cmail_body = ('<p>Der Flow <b>Fehlerbenachrichtigung</b> der Lösung BS-BF ist fehlgeschlagen – neue Einträge im '
                  'Fehlerprotokoll werden derzeit nicht oder mehrfach gemeldet.</p>'
                  '<p>@{if(%s, \'Die Mail wurde gesendet, das Markieren als benachrichtigt ist gescheitert: Dieselben '
                  'Einträge werden wiederholt gemeldet. Schreibrechte des Dienstkontos und Spalte Benachrichtigt prüfen.\', '
                  '\'Liste, Spalte Benachrichtigt (Skript New-BSBFFehlerprotokollListe.ps1 erneut ausführen), Rechte des '
                  'Dienstkontos und bsbf_FehlerEmpfaenger prüfen.\')}</p>'
                  '<p><a href="@{%s}">Flow-Ausführung öffnen</a> (dort steht die genaue Fehlermeldung)</p>'
                  '<p style="color:#666">Diese Meldung kommt höchstens etwa einmal je Stunde.</p>'
                  % (gescheitert_beim_markieren, run_link))
    cond_c = 'Bedingung_-_Empfänger_hinterlegt_und_erste_Meldung_der_Stunde'
    catch_actions = {
        cond_c: {
            'type': 'If', 'runAfter': {},
            'expression': {'and': [{'not': {'equals': ["@empty(%s)" % par(p_err), True]}},
                                   {'less': ["@int(formatDateTime(coalesce(trigger()?['scheduledTime'], "
                                             "trigger()?['startTime']), 'mm'))", interval]}]},
            'actions': {'Fehlermail_an_Administratoren_senden': {
                'type': 'OpenApiConnection', 'runAfter': {},
                'inputs': {'host': {'connectionName': 'shared_office365', 'operationId': 'SendEmailV2', 'apiId': OL_API},
                           'parameters': {'emailMessage/To': '@' + par(p_err),
                                          'emailMessage/Subject': 'Power Automate – Flow Fehlerbenachrichtigung (BS-BF) fehlgeschlagen',
                                          'emailMessage/Body': cmail_body, 'emailMessage/Importance': 'High'},
                           'authentication': "@parameters('$authentication')"}}},
            'description': 'Nur im ersten geplanten Lauf jeder Stunde (Planzeit des Auslösers), damit ein Dauerfehler '
                           'keine Mailflut auslöst.'},
        'Beenden_-_Fehlgeschlagen': {
            'type': 'Terminate',
            'runAfter': {cond_c: ['Succeeded', 'Failed', 'Skipped', 'TimedOut']},
            'inputs': {'runStatus': 'Failed', 'runError': {'code': 'Fehler', 'message': 'Fehlerbenachrichtigung fehlgeschlagen.'}}}}
    actions = {
        try_name: {'type': 'Scope', 'runAfter': {}, 'actions': try_actions,
                   'description': 'Neue Einträge sammeln, melden und als benachrichtigt markieren.'},
        catch_name: {'type': 'Scope', 'runAfter': {try_name: ['Failed', 'TimedOut']}, 'actions': catch_actions,
                     'description': 'Eigener Fehler: Direktmail (gedrosselt), bewusst kein Eintrag ins Fehlerprotokoll.'}}
    trig_name = 'Wiederholung_-_alle_%d_Minuten' % interval
    # Startzeit auf eine volle Stunde: Läufe liegen dann bei :00, :15, … – genau einer je Stunde im Drosselfenster
    trig = {'type': 'Recurrence', 'recurrence': {'interval': interval, 'frequency': 'Minute',
                                                 'startTime': '2026-01-01T00:00:00Z'},
            'runtimeConfiguration': {'concurrency': {'runs': 1}},
            'description': 'Sammelbenachrichtigung: eine Mail je Lauf. Höchstens ein Lauf gleichzeitig (kein Doppelversand).'}
    return {
        '$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
        'contentVersion': '1.0.0.0',
        'parameters': params_block,
        'triggers': {trig_name: trig},
        'actions': actions,
        'outputs': {}}
