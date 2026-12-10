# BS-BF | APPL | Info | WF-Nintex_Info-SOC_Mail_Ändern

| | |
|---|---|
| Unterweb | APPL |
| Liste | Info |
| Ursprung | Nintex-Workflow „WF-Nintex_Info-SOC_Mail_Ändern“ |
| Start | beim Ändern |
| Aktionen | 30 |
| Flow-ID | `f6b20c26-c7e3-5d91-8e24-e8eb186a4e29` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (Aenderungsmail, BesitzerNamen) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, EndDate, EventDate, KI, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN BesitzerNamen (Text) = Feld[Editor:User]
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[_UIVersionString:Text] NotEqual "1.0")
  PARALLEL (7 Zweige)
    ZWEIG 1
      WENN Feld[MailREMOst:Boolean] Equal True
        MAIL an=[Konto:buero\g940572] cc=[Konto:buero\z251479] bcc=[]
             Betreff: SOC-Info&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "SOC-Info" des Security Operations Center wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
    ZWEIG 2
      WENN Feld[MailREMSued:Boolean] Equal True
        MAIL an=[Konto:buero\g940571] cc=[Konto:buero\z251479] bcc=[]
             Betreff: SOC-Info&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "SOC-Info" des Security Operations Center wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
    ZWEIG 3
      WENN Feld[MailREMWest:Boolean] Equal True
        MAIL an=[Konto:buero\g940570] cc=[Konto:buero\z251479] bcc=[]
             Betreff: SOC-Info&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der " SOC -Info" des Security Operations Center wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:Even
    ZWEIG 4
      WENN Feld[MailREMMitte:Boolean] Equal True
        MAIL an=[Konto:buero\g940575] cc=[Konto:buero\z251479] bcc=[]
             Betreff: SOC-Info ** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der " SOC -Info" des Security Operations Center wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:Even
    ZWEIG 5
      WENN Feld[MailREMNord:Boolean] Equal True
        MAIL an=[Konto:buero\g940576] cc=[Konto:buero\z251479] bcc=[]
             Betreff: SOC-Info&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "SOC- Info " des Security Operations Center wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:Even
    ZWEIG 6
      WENN Feld[MailZEM:Boolean] Equal True
        MAIL an=[Konto:buero\f001458, Konto:buero\f001457] cc=[Konto:buero\z631217] bcc=[]
             Betreff: SOC-Info&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "SOC-Info" des Security Operations Center wurde folgende Meldung geändert. {Feld:Category} KUNDEN-INFO notwendig? {Feld:KI} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Loc
    ZWEIG 7
      WENN Feld[MailBT:Boolean] Equal True
        MAIL an=[Konto:buero\z643139] cc=[] bcc=[]
             Betreff: SOC-Info&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "SOC- Info " des Security Operations Center wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:Even
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `Element_aktualisieren_-_GeändertNamen`
- `Elementdaten_nachführen_-_GeändertNamen`
- `Bedingung_-_Änderungs-Mail_ist_Ja_und_Version_ist_nicht_1.0`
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
- `E-Mail_senden_-_an_f001458_1`
- `Bedingung_-_Mail-intern_ist_Ja`
- `E-Mail_senden_-_an_z643139`
- `Element_aktualisieren_-_Änderungs-Mail`
- `Elementdaten_nachführen_-_Änderungs-Mail`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
