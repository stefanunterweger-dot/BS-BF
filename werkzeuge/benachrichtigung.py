# -*- coding: utf-8 -*-
"""Zusätzlicher Flow: Benachrichtigung bei neuem Eintrag in der Fehlerprotokoll-Liste.

Kein Gegenstück in SharePoint 2016. Die Flows schreiben Fehler in die Liste bsbf_FehlerprotokollListe der
Stamm-Websitesammlung; dieser Flow verständigt die Empfänger aus bsbf_FehlerEmpfaenger.
Er schreibt seine eigenen Fehler bewusst NICHT ins Protokoll (sonst Endlosschleife bei Mailfehlern).
"""

from flow_generator import SP_API, OL_API


def q(s):
    return "'" + s.replace("'", "''") + "'"


def definition(p_sitecoll, p_errlog, p_err, tz, interval, params_block):
    tb = "triggerBody()"
    feld = lambda f: "%s?[%s]" % (tb, q(f))
    nl = "decodeUriComponent('%0A')"
    zeit = ("if(empty(%s), '', formatDateTime(convertFromUtc(%s, %s), 'dd.MM.yyyy HH:mm:ss'))"
            % (feld('Zeitpunkt'), feld('Zeitpunkt'), q(tz)))
    zeile = lambda label, expr: '<tr><td style="padding:2px 12px 2px 0"><b>%s</b></td><td>@{%s}</td></tr>' % (label, expr)
    link = lambda label, expr: ('<tr><td style="padding:2px 12px 2px 0"><b>%s</b></td><td>@{if(empty(%s), \'–\', '
                                'concat(\'<a href="\', %s, \'">öffnen</a>\'))}</td></tr>' % (label, expr, expr))
    body = ('<p>Ein Flow der Lösung BS-BF ist fehlgeschlagen.</p><table>'
            + zeile('Flow', feld('Title'))
            + zeile('Zeitpunkt', zeit)
            + zeile('Unterweb', feld('Unterweb'))
            + zeile('Liste', feld('Liste'))
            + link('Ausführung', feld('Ausfuehrung'))
            + link('Element', feld('ElementLink'))
            + link('Protokolleintrag', feld('{Link}'))
            + '</table><p><b>Fehlermeldung:</b><br>@{replace(coalesce(%s, \'\'), %s, \'<br>\')}</p>' % (feld('Fehlermeldung'), nl)
            + '<p style="color:#666">Automatische Nachricht des Flows „Fehlerbenachrichtigung“. Empfänger: '
              'Umgebungsvariable bsbf_FehlerEmpfaenger. Bearbeitungsstatus bitte in der Liste pflegen.</p>')
    trig_name = 'Wenn_ein_Fehler_protokolliert_wird'
    trig = {'recurrence': {'interval': interval, 'frequency': 'Minute'},
            'splitOn': "@triggerOutputs()?['body/value']",
            'type': 'OpenApiConnection',
            'inputs': {'host': {'connectionName': 'shared_sharepointonline', 'operationId': 'GetOnNewItems', 'apiId': SP_API},
                       'parameters': {'dataset': "@parameters(%s)" % q(p_sitecoll), 'table': "@parameters(%s)" % q(p_errlog)},
                       'authentication': "@parameters('$authentication')"},
            'description': 'Neuer Eintrag in der Fehlerprotokoll-Liste der Stamm-Websitesammlung.'}
    mail = {'type': 'OpenApiConnection', 'runAfter': {},
            'inputs': {'host': {'connectionName': 'shared_office365', 'operationId': 'SendEmailV2', 'apiId': OL_API},
                       'parameters': {'emailMessage/To': "@parameters(%s)" % q(p_err),
                                      'emailMessage/Subject': "Power Automate – Fehler im Flow @{%s}" % feld('Title'),
                                      'emailMessage/Body': body, 'emailMessage/Importance': 'High'},
                       'authentication': "@parameters('$authentication')"},
            'description': 'Empfänger: Umgebungsvariable bsbf_FehlerEmpfaenger (mehrere Adressen mit ; trennen).'}
    actions = {'Bedingung_-_Fehler-Empfänger_hinterlegt': {
        'type': 'If', 'runAfter': {},
        'expression': {'and': [{'not': {'equals': ["@empty(parameters(%s))" % q(p_err), True]}}]},
        'actions': {'Fehlerbenachrichtigung_senden': mail},
        'description': 'Ohne Empfänger wird nichts gesendet (der Eintrag bleibt in der Liste).'}}
    return {
        '$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
        'contentVersion': '1.0.0.0',
        'parameters': params_block,
        'triggers': {trig_name: trig},
        'actions': actions,
        'outputs': {}}
