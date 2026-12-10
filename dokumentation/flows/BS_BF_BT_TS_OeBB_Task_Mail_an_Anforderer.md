# BS-BF | BT/TS | ÖBB-Task | Mail_an_Anforderer

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | ÖBB-Task |
| Ursprung | Nintex-Workflow „Mail_an_Anforderer“ |
| Start | beim Ändern |
| Aktionen | 21 |
| Flow-ID | `f7f7d621-b795-56b4-9518-a64308cd8cf1` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Liste mit mehr als 12 Nachschlagespalten: Auslöser und Aktualisierung sind über die Ansicht (Umgebungsvariable bsbf_Ansicht_BT_TS_OeBB_Task) auf die benötigten Spalten begrenzt.
- Felder werden im Ablauf geschrieben und danach wieder gelesen (MailAnforderer) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): ArtdesTask, AssignedTo, Bereich, SG_KBC, Title, Versionsart, angefordertvon, betrifft.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
PROTOKOLL "started {CurrentTime}  {CurrentDate}"
WENN Feld[MailAnforderer:Choice] Equal "Ja"
  VAR varTaskName (Text) = "{Feld:Title}"
  VAR varTaskNr (Text) = "{Feld:OeBBID}"
  VAR varTaskStatus (Text) = Feld[Status0:Lookup]
  VAR varStatusOEBB (Text) = Feld[TaskStatusOeBB:Text]
  VAR varAngefordertVon (User) = Feld[angefordertvon:User]
  PROTOKOLL "varTaskStatus: '{Var:varTaskStatus}'
varStatusOEBB: '{Var:varStatusOEBB}'
varAngefordertVon: '{Var:varAngefordertVon}'
varTaskName: '{Var:varTaskName}'
varTaskNr: '{Var:varTaskNr}'"
  MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varAngefordertVon')]}] cc=[] bcc=[]
       Betreff: Aktueller Status ÖBBTask-{Var:varTaskNr} '{Feld:Title}'
       Text: Sehr geehrter Ticketmelder, der ÖBB-Task {Var:varTaskNr} " {Var:varTaskName} " hat aktuell folgende Stati: Status: " {Var:varTaskStatus} " TastStatusOEBB: " {Var:varStatusOEBB} " Wenn sie sich im ÖBB-Netzwerk befinden, klicken sie hier für weitere Informationen Dies ist eine automatisch erstellte E-
  PROTOKOLL "mail versendet"
  ELEMENT AKTUALISIEREN aktuelles: MailAnforderer="Nein"
SONST
  PROTOKOLL "Bedingung nicht erfüllt! Keine E-Mail Benachrichtigung versendet."
PROTOKOLL "ended {CurrentTime}  {CurrentDate}"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `Bedingung_-_MailAnforderer_ist_Ja`
- `Variable_setzen_-_varTaskName`
- `Variable_setzen_-_varTaskNr`
- `Variable_setzen_-_varTaskStatus`
- `Variable_setzen_-_varStatusOEBB`
- `Variable_setzen_-_varAngefordertVon`
- `Variable_setzen_-_varAngefordertVon_Anzeigename`
- `E-Mail_senden_-_an_varAngefordertVon`
- `Element_aktualisieren_-_MailAnforderer`
- `Elementdaten_nachführen_-_MailAnforderer`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
