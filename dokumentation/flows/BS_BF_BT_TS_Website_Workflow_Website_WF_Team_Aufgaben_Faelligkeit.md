# BS-BF | BT/TS | Website-Workflow | Website-WF_Team-Aufgaben_Fälligkeit

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | – |
| Ursprung | Nintex-Workflow „Website-WF_Team-Aufgaben_Fälligkeit“ |
| Start | nach Zeitplan |
| Aktionen | 24 |
| Flow-ID | `90672927-bb47-5190-aff4-a8da478383bb` |

## Hinweise zur Umsetzung

- Website-Workflow: Der Nintex-Zeitplan ist nicht im Export enthalten. Der Flow läuft nach dem Zeitplan aus konfiguration/solution.json (zeitplanWebsiteWorkflow) – bitte prüfen.
- Personenfeld zugewiesen an erlaubt auch SharePoint-Gruppen: der Connector liefert für Gruppen keine E-Mail-Adresse, diese Empfänger entfallen – bei Bedarf Gruppe als Empfänger ergänzen oder E-Mail-aktivierte Gruppe verwenden.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
ABFRAGE Liste "Team Aufgaben" -> Var[ListColl]  CAML: <Query><Lists><List Title='Team Aufgaben' ID='{dfef29be-cb39-4084-a3b7-a6e1665a3678}' /></Lists><ViewFields><FieldRef Name='ID' /></ViewFields><Where><And><Neq><FieldRef Name='Status' /><Value Type='Choice'>Abgeschlossen</Value></Neq><Eq><FieldRef Name='Jahres_x002d_Thema' /><Value Type='Boolean'>Ne
FÜR JEDES Var[ListItemID] IN Var[ListColl]
  PROTOKOLL "{Var:ListItemID}"
  VAR varTitel (Text) = Listedfef29be-cb39-4084-a3b7-a6e1665a3678[Title wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}]
  PROTOKOLL "{Var:varTitel}"
  VAR varTermin (Text) = Listedfef29be-cb39-4084-a3b7-a6e1665a3678[DueDate wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}]
  PROTOKOLL "{Var:varTermin}"
  VAR varSM (Text) = Listedfef29be-cb39-4084-a3b7-a6e1665a3678[SM wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}]
  PROTOKOLL "{Var:varSM}"
  VAR varTeam (Text) = Listedfef29be-cb39-4084-a3b7-a6e1665a3678[Team wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}]
  PROTOKOLL "{Var:varTeam}"
  WENN Listedfef29be-cb39-4084-a3b7-a6e1665a3678[AssignedTo wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}] NotIsEmpty ""
    VAR varZugewiesenAn (User) = Listedfef29be-cb39-4084-a3b7-a6e1665a3678[AssignedTo wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}]
    PROTOKOLL "{Var:varZugewiesenAn}"
  VAR varStatus (Text) = Listedfef29be-cb39-4084-a3b7-a6e1665a3678[Status wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}]
  WENN Listedfef29be-cb39-4084-a3b7-a6e1665a3678[DueDate wo ID={'v': 'var', 'name': 'ListItemID', 'vtype': 'Number'}] LessThanOrEqual "{CurrentDate}"
    VAR varAbgelaufen (Text) = "abgelaufen"
    PROTOKOLL "Bedingung erfüllt
Team: {Var:varTeam}
SM: {Var:varSM}
Zugewiesen an: {Var:varZugewiesenAn}
Titel: {Var:varTitel}
Termin: {Var:varTermin}
Status: {Var:varStatus}
Abgelaufen: {Var:varAbgelaufen}"
    MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varSM')]}] cc=[] bcc=[]
         Betreff: (SM) "TA"&nbsp;{Var:varTeam} abgelaufen!
         Text: &lt;body bgcolor="#00FFFF"&gt; Sehr geehrter {Var:varTeam} -Servicemanager! Bei " {Var:varTeam} " in den Team Aufgaben ist der Termin der Team- Aufgabe " {Var:ListItemID} " - " {Var:varTitel} " {Var:varTermin} abgelaufen . Status : {Var:varStatus} &lt;/body&gt;
    WENN Var[varZugewiesenAn] NotIsEmpty ""
      MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varZugewiesenAn')]}] cc=[] bcc=[]
           Betreff: "TA"&nbsp;{Var:varTeam} abgelaufen!
           Text: &lt;body bgcolor="#00FFFF"&gt; Sehr geehrter Aufgaben-Verantwortlicher ! Bei " {Var:varTeam} " in den Team Aufgaben ist der Termin der Team- Aufgabe " {Var:ListItemID} " - " {Var:varTitel} " {Var:varTermin} abgelaufen . Status : {Var:varStatus} &lt;/body&gt;
PROTOKOLL "Abgelaufen: {Var:varAbgelaufen}"
WENN Var[varAbgelaufen] Equal "abgelaufen"
  MAIL an=[Konto:buero\z279908] cc=[Konto:buero\z643139, Konto:buero\z177542] bcc=[]
       Betreff: (TL) "TA" sind abgelaufen!
       Text: &lt;body bgcolor="#00FFFF"&gt; Sehr geehrter Teamleiter! Einige " Team-Aufgaben " sind in deinem Team abgelaufen! &lt;/body&gt;
  VAR varAbgelaufen (Text) = "kein Termin"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Elemente_abrufen_-_Team_Aufgaben`
- `Für_jedes_Element_-_ListColl`
- `Variable_setzen_-_varTitel`
- `Variable_setzen_-_varTermin`
- `Variable_setzen_-_varSM`
- `Variable_setzen_-_varTeam`
- `Bedingung_-_AssignedTo_ist_nicht_leer`
- `Variable_setzen_-_varZugewiesenAn`
- `Variable_setzen_-_varStatus`
- `Bedingung_-_DueDate_bis_CurrentDate`
- `Variable_setzen_-_varAbgelaufen`
- `E-Mail_senden_-_an_varSM`
- `Bedingung_-_varZugewiesenAn_ist_nicht_leer`
- `E-Mail_senden_-_an_varZugewiesenAn`
- `Bedingung_-_varAbgelaufen_ist_abgelaufen`
- `E-Mail_senden_-_an_z279908`
- `Variable_setzen_-_varAbgelaufen_2`
- `Fehler_-_Behandlung`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
