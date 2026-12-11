# BS-BF | LS | LS-Info | WF-Nintex_Info-LS_Mail_neu

| | |
|---|---|
| Unterweb | LS |
| Liste | LS-Info |
| Ursprung | Nintex-Workflow „WF-Nintex_Info-LS_Mail_neu“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 40 |
| Flow-ID | `49061258-8531-508e-b07f-3a3f0a91cb26` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (BesitzerNamen) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, EndDate, EventDate, KI, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN BesitzerNamen (Text) = Feld[Editor:User]
PARALLEL (12 Zweige)
  ZWEIG 1
    WENN Feld[MailREMOst:Boolean] Equal True
      MAIL an=[Konto:buero\g940572] cc=[Konto:buero\z251479] bcc=[]
           Betreff: LS-Info&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Ost (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 2
    WENN Feld[MailREMSued:Boolean] Equal True
      MAIL an=[Konto:buero\g940571] cc=[Konto:buero\z251479] bcc=[]
           Betreff: LS-Info&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Süd (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 3
    WENN Feld[MailREMWest:Boolean] Equal True
      MAIL an=[Konto:buero\g940570] cc=[Konto:buero\z251479] bcc=[]
           Betreff: LS-Info&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-West (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 4
    WENN Feld[MailREMMitte:Boolean] Equal True
      MAIL an=[Konto:buero\g940575] cc=[Konto:buero\z251479] bcc=[]
           Betreff: LS-Info&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Mitte (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 5
    WENN Feld[MailREMNord:Boolean] Equal True
      MAIL an=[Konto:buero\g940576] cc=[Konto:buero\z251479] bcc=[]
           Betreff: LS-Info&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Nord (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 6
    WENN Feld[MailZEM:Boolean] Equal True
      MAIL an=[Konto:buero\f001458, Konto:buero\f001457] cc=[Konto:buero\z631217] bcc=[]
           Betreff: LS-Info&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} KUNDEN-INFO notwendig? {Feld:KI} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Loc
      PROTOKOLL "Mail an  Infra-TE BN-NM-Basa-Turnus (INFRA.BS), Infra-TE BN-NM-Bada-Turnus (INFRA.BS)  und Praunshofer Stefan versendet."
  ZWEIG 7
    WENN Feld[MailBT:Boolean] Equal True
      MAIL an=[Konto:buero\z259993, Konto:buero\f001956, Konto:buero\f001957, Konto:buero\f001958, Konto:buero\f001959, Konto:buero\f001960, Konto:buero\f050220] cc=[] bcc=[]
           Betreff: LS-Info-ALL&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  LS-Team versendet."
  ZWEIG 8
    WENN Feld[Mail_x002d_LS_x002d_Ost:Boolean] Equal True
      MAIL an=[Konto:buero\f001960, Konto:buero\z637519, Konto:buero\z214199] cc=[] bcc=[]
           Betreff: LS-Info-Ost&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  LS-Team-Ost versendet."
  ZWEIG 9
    WENN Feld[Mail_x002d_LS_x002d_Sued:Boolean] Equal True
      MAIL an=[Konto:buero\f001959, Konto:buero\z240274, Konto:buero\z161738] cc=[] bcc=[]
           Betreff: LS-Info-Ost&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  LS-Team-Sued versendet."
  ZWEIG 10
    WENN Feld[Mail_x002d_LS_x002d_West:Boolean] Equal True
      MAIL an=[Konto:buero\f001956, Konto:buero\z214199, Konto:buero\z277984] cc=[] bcc=[]
           Betreff: LS-Info-West&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  LS-Team-West versendet."
  ZWEIG 11
    WENN Feld[Mail_x002d_LS_x002d_Mitte:Boolean] Equal True
      MAIL an=[Konto:buero\f001958, Konto:buero\z248201] cc=[] bcc=[]
           Betreff: LS-Info-Mitte&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  LS-Team-Mitte versendet."
  ZWEIG 12
    WENN Feld[Mail_x002d_LS_x002d_Nord:Boolean] Equal True
      MAIL an=[Konto:buero\f001957, Konto:buero\z214074] cc=[] bcc=[]
           Betreff: LS-Info-Nord&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "LS-Info" der Leit- und Sicherungstechnik wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  LS-Team-Nord versendet."
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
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
- `E-Mail_senden_-_an_f001458_1`
- `Bedingung_-_Mail-LS-ALL_ist_Ja`
- `Empfänger_zuordnen_-_An_z259993_6`
- `E-Mail_senden_-_an_z259993_6`
- `Bedingung_-_Mail-LS-Ost_ist_Ja`
- `E-Mail_senden_-_an_f001960_2`
- `Bedingung_-_Mail-LS-Sued_ist_Ja`
- `E-Mail_senden_-_an_f001959_2`
- `Bedingung_-_Mail-LS-West_ist_Ja`
- `E-Mail_senden_-_an_f001956_2`
- `Bedingung_-_Mail-LS-Mitte_ist_Ja`
- `E-Mail_senden_-_an_f001958_1`
- `Bedingung_-_Mail-LS-Nord_ist_Ja`
- `E-Mail_senden_-_an_f001957_1`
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
