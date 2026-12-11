# BS-BF | BT/TS | InfoAllgemein | WF-Nintex_InfoAllgemein_Mail_neu

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | InfoAllgemein |
| Ursprung | Nintex-Workflow „WF-Nintex_InfoAllgemein_Mail_neu“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 30 |
| Flow-ID | `01257dfb-bf7e-5da9-a3e6-ed3ba04b1c96` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (BesitzerNamen) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, EndDate, EventDate, KI, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN BesitzerNamen (Text) = Feld[Editor:User]
PARALLEL (7 Zweige)
  ZWEIG 1
    WENN Feld[MailREMOst:Boolean] Equal True
      MAIL an=[Konto:buero\g940572] cc=[] bcc=[]
           Betreff: Info-Allgemein-BT&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Ost (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 2
    WENN Feld[MailREMSued:Boolean] Equal True
      MAIL an=[Konto:buero\g940571] cc=[] bcc=[]
           Betreff: Info-Allgemein-BT&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Süd (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 3
    WENN Feld[MailREMWest:Boolean] Equal True
      MAIL an=[Konto:buero\g940570] cc=[] bcc=[]
           Betreff: Info-Allgemein-BT&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-West (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 4
    WENN Feld[MailREMMitte:Boolean] Equal True
      MAIL an=[Konto:buero\g940575] cc=[] bcc=[]
           Betreff: Info-Allgemein-BT&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Mitte (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 5
    WENN Feld[MailREMNord:Boolean] Equal True
      MAIL an=[Konto:buero\g940576] cc=[] bcc=[]
           Betreff: Info-Allgemein-BT&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  Infra-TE BN-EM-Nord (INFRA.BS)  und Geith Alex versendet."
  ZWEIG 6
    WENN Feld[MailZEM:Boolean] Equal True
      MAIL an=[Konto:buero\f001458, Konto:buero\f001457] cc=[Konto:buero\z631217] bcc=[]
           Betreff: Info-Allgemein-BT&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung erstellt. {Feld:Category} KUNDEN-INFO notwendig? {Feld:KI} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Loc
      PROTOKOLL "Mail an  Infra-TE BN-NM-Basa-Turnus (INFRA.BS), Infra-TE BN-NM-Bada-Turnus (INFRA.BS)  und Praunshofer Stefan versendet."
  ZWEIG 7
    WENN Feld[MailBT:Boolean] Equal True
      MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
           Betreff: Info-Allgemein-BT&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
           Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventD
      PROTOKOLL "Mail an  BK-Team versendet."
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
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
- `Bedingung_-_Mail-BT_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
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
