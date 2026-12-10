# BS-BF | BT/TS | Team Aufgaben | NWF_BS-TBF-BK-Team-Aufgaben_Mail_erstellt

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | Team Aufgaben |
| Ursprung | Nintex-Workflow „NWF_BS-TBF-BK-Team-Aufgaben_Mail_erstellt“ |
| Start | beim Erstellen |
| Aktionen | 39 |
| Flow-ID | `f364a5e1-d7cd-5e22-a6aa-c17d5c5df3c8` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder werden im Ablauf geschrieben und danach wieder gelesen (AbgeschlossenAm, AngefordertanNamen, GeaendertNamen, MailAnforderer, MailSendeInfo) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): AngefordertVon, AssignedTo, Aufwand, Body, DueDate, MailAnforderer, Team, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN GeaendertNamen (Text) = Feld[AssignedTo:UserMulti]
FELD SETZEN AngefordertanNamen (Text) = Feld[AngefordertVon:User]
FELD SETZEN IDTA (Number) = Feld[ID:Counter]
VAR varSM (Text) = Feld[SM:Text]
PARALLEL (2 Zweige)
  ZWEIG 1
    WENN Feld[Status:Choice] Equal "Abgeschlossen"
      MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varSM')]}] cc=[Konto:buero\z279908] bcc=[]
           Betreff: (SM)&nbsp;TA-{Feld:ID}&nbsp;{Feld:Team}:&nbsp;"{Feld:Title}"&nbsp;abgeschlossen
           Text: &lt;body bgcolor="#FFFF33"&gt; Hallo {Feld:Team} - Servicemanager ! (+TL) Eine {Feld:Team} -Team-Aufgabe an {Feld:GeaendertNamen} wurde durch {InitiatorsDisplayName} abgeschlossen. *** TA- {Feld:ID} *** {Feld:Title} *** {Feld:Body} Status-Zusatz-Info: {Feld:StatusZusatzInfo} Aufwand: {Feld:Aufwand} 
           (Anhänge des Elements mitsenden)
      MAIL an=[Konto:buero\z643139] cc=[] bcc=[]
           Betreff: (AD)&nbsp;TA-{Feld:ID}&nbsp;{Feld:Team}:&nbsp;"{Feld:Title}"&nbsp;abgeschlossen
           Text: &lt;body bgcolor="#FFFF33"&gt; Hallo ADMIN ! Eine {Feld:Team} -Team-Aufgabe an {Feld:GeaendertNamen} wurde durch {InitiatorsDisplayName} abgeschlossen . *** TA- {Feld:ID} *** {Feld:Title} *** {Feld:Body} Status-Zusatz-Info: {Feld:StatusZusatzInfo} Aufwand: {Feld:Aufwand} Std Servicemanager- {Feld:Te
      WENN Feld[AbgeschlossenAm:Text] IsEmpty ""
        VAR varAbgeschlossenAm (Text) = "{CurrentDate}"
        FELD SETZEN AbgeschlossenAm (Text) = Var[varAbgeschlossenAm]
      FELD SETZEN PercentComplete (Number) = "1"
  ZWEIG 2
    WENN Feld[Status:Choice] NotEqual "Abgeschlossen"
      MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varSM')]}] cc=[] bcc=[]
           Betreff: (SM)&nbsp;TA-{Feld:ID}&nbsp;{Feld:Team}:&nbsp;"{Feld:Title}"&nbsp;erstellt
           Text: &lt;body bgcolor="#00FFFF"&gt; Hallo {Feld:Team} - Servicemanager! Eine {Feld:Team} -Team-Aufgabe wurde an {Feld:GeaendertNamen} zugewiesen . *** TA- {Feld:ID} *** {Feld:Title} *** {Feld:Body} Status: {Feld:Status} {Feld:StatusZusatzInfo} Angefordert von/am: {Feld:AngefordertanNamen} / {Feld:StartDa
           (Anhänge des Elements mitsenden)
      MAIL an=[Konto:buero\z643139] cc=[] bcc=[]
           Betreff: (AD) TA-{Feld:ID}&nbsp;{Feld:Team}:&nbsp;"{Feld:Title}"&nbsp;erstellt
           Text: &lt;body bgcolor="#00FFFF"&gt; Hallo ADMIN ! Eine {Feld:Team} -Team-Aufgabe wurde an {Feld:GeaendertNamen} zugewiesen . *** TA- {Feld:ID} *** {Feld:Title} *** {Feld:Body} Status : {Feld:Status} {Feld:StatusZusatzInfo} Angefordert von/am: {Feld:AngefordertanNamen} / {Feld:StartDate} Erstellt durch: {
           (Anhänge des Elements mitsenden)
WENN Feld[MailAnforderer:Choice] Equal "Ja"
  WARTEN 15 Minuten
  MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('item', 'AngefordertVon')]}] cc=[] bcc=[]
       Betreff: TA-{Feld:ID}&nbsp;{Feld:Team}:&nbsp;"{Feld:Title}"&nbsp;Statusinfo
       Text: &lt;body bgcolor="#CCFF33"&gt; Sg. Anforderer Die Anforderung wurde durch {Feld:GeaendertNamen} durchgeführt und hat den Status {Feld:Status} . *** TA- {Feld:ID} * ** {Feld:Title} *** {Feld:Body} Status: {Feld:Status} {Feld:StatusZusatzInfo} Angefordert von/am: {Feld:AngefordertanNamen} / {Feld:Star
  FELD SETZEN MailSendeInfo (Text) = Feld[AngefordertVon:User]
  PROTOKOLL "Mail versendet an {Feld:MailSendeInfo}"
  FELD SETZEN MailAnforderer (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Bedingung_-_Element_hat_Anhänge`
- `Anhänge_abrufen`
- `Für_jeden_Anhang`
- `Anhanginhalt_abrufen`
- `Anhang_zur_Liste_hinzufügen`
- `Element_aktualisieren_-_zugewiesen_an_Namen_angefordert_von_Namen_TA-ID`
- `Elementdaten_nachführen_-_zugewiesen_an_Namen_angefordert_von_Namen_TA-ID`
- `Variable_setzen_-_varSM`
- `Bedingung_-_Status_ist_Abgeschlossen`
- `E-Mail_senden_-_an_varSM`
- `E-Mail_senden_-_an_z643139`
- `Bedingung_-_abgeschlossen_am_ist_leer`
- `Variable_setzen_-_varAbgeschlossenAm`
- `Element_aktualisieren_-_abgeschlossen_am`
- `Elementdaten_nachführen_-_abgeschlossen_am`
- `Element_aktualisieren_-_Complete`
- `Elementdaten_nachführen_-_Complete`
- `Bedingung_-_Status_ist_nicht_Abgeschlossen`
- `E-Mail_senden_-_an_varSM_2`
- `E-Mail_senden_-_an_z643139_2`
- `Bedingung_-_MailAnforderer_ist_Ja`
- `Verzögerung_-_15_Minuten`
- `Element_nach_Wartezeit_neu_abrufen`
- `Elementdaten_nachführen_-_nach_Wartezeit`
- `Bedingung_-_nach_Wartezeit_weiterhin_MailAnforderer_ist_Ja`
- `E-Mail_senden_-_an_angefordert_von`
- `Element_aktualisieren_-_MailSendeInfo`
- `Elementdaten_nachführen_-_MailSendeInfo`
- `Element_aktualisieren_-_MailAnforderer`
- `Elementdaten_nachführen_-_MailAnforderer`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
