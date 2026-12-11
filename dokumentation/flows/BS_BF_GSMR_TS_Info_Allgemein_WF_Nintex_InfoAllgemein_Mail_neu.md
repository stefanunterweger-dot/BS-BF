# BS-BF | GSMR/TS | Info Allgemein | WF-Nintex_InfoAllgemein_Mail_neu

| | |
|---|---|
| Unterweb | GSMR/TS |
| Liste | Info Allgemein |
| Ursprung | Nintex-Workflow „WF-Nintex_InfoAllgemein_Mail_neu“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 30 |
| Flow-ID | `43f95c21-2910-5797-bd51-23e720f2ca71` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (BesitzerNamen) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, Category, EndDate, EventDate, KI, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN BesitzerNamen (Text) = Feld[Editor:User]
PARALLEL (7 Zweige)
  ZWEIG 1
    WENN Feld[MailREMOst:Boolean] Equal True
      MAIL an=[Konto:buero\g940572] cc=[Konto:buero\z251479] bcc=[]
           Betreff: Info-Allgemein-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" von GSMR wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {
  ZWEIG 2
    WENN Feld[MailREMSued:Boolean] Equal True
      MAIL an=[Konto:buero\g940571] cc=[Konto:buero\z251479] bcc=[]
           Betreff: Info-Allgemein-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" von GSMR wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {
  ZWEIG 3
    WENN Feld[MailREMWest:Boolean] Equal True
      MAIL an=[Konto:buero\g940570] cc=[Konto:buero\z251479] bcc=[]
           Betreff: Info-Allgemein-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" von GSMR wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {
  ZWEIG 4
    WENN Feld[MailREMMitte:Boolean] Equal True
      MAIL an=[Konto:buero\g940575] cc=[Konto:buero\z251479] bcc=[]
           Betreff: Info-Allgemein-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" von GSMR wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {
  ZWEIG 5
    WENN Feld[MailREMNord:Boolean] Equal True
      MAIL an=[Konto:buero\g940576] cc=[Konto:buero\z251479] bcc=[]
           Betreff: Info-Allgemein-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" von GSMR wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {
  ZWEIG 6
    WENN Feld[MailZEM:Boolean] Equal True
      MAIL an=[Konto:buero\f001458] cc=[Konto:buero\z631217] bcc=[]
           Betreff: Info-Allgemein-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" von GSMR wurde folgende Meldung erstellt. {Feld:Category} KUNDEN-INFO notwendig? {Feld:KI} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangsze
  ZWEIG 7
    WENN Feld[MailBT:Boolean] Equal True
      MAIL an=[SP-Gruppe:BS-TBF-GSMR-Team] cc=[] bcc=[]
           Betreff: Info-Allgemein-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" von GSMR wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_BS-TBF-GSMR-Team`
- `Element_aktualisieren_-_GeändertNamen`
- `Elementdaten_nachführen_-_GeändertNamen`
- `Bedingung_-_Mail-EM-Ost_ist_Ja`
- `E-Mail_senden_-_an_g940572`
- `Bedingung_-_Mail-EM-Süd_ist_Ja`
- `E-Mail_senden_-_an_g940571`
- `Bedingung_-_Mail-EM-West_ist_Ja`
- `E-Mail_senden_-_an_g940570`
- `Bedingung_-_Mail-EM-Mitte_ist_Ja`
- `E-Mail_senden_-_an_g940575`
- `Bedingung_-_Mail-EM-Nord_ist_Ja`
- `E-Mail_senden_-_an_g940576`
- `Bedingung_-_Mail-NM_ist_Ja`
- `E-Mail_senden_-_an_f001458`
- `Bedingung_-_Mail-GSMR_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_BS-TBF-GSMR-Team`
- `Element_aktualisieren_-_Änderungs-Mail`
- `Elementdaten_nachführen_-_Änderungs-Mail`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
