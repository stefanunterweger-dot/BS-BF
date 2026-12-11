# BS-BF | TEPOS | TEPOS-Info | WF-Nintex_Info-TEPOS_Mail_Ändern

| | |
|---|---|
| Unterweb | TEPOS |
| Liste | TEPOS-Info |
| Ursprung | Nintex-Workflow „WF-Nintex_Info-TEPOS_Mail_Ändern“ |
| Kundenstatus | orange |
| Start | beim Ändern |
| Aktionen | 34 |
| Flow-ID | `850d81b8-7d29-5c72-92f6-b8f6752dbe1f` |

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
             Betreff: Info-Allgemein-BT&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld
    ZWEIG 2
      WENN Feld[MailREMSued:Boolean] Equal True
        MAIL an=[Konto:buero\g940571] cc=[Konto:buero\z251479] bcc=[]
             Betreff: Info-Allgemein-BT&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld
    ZWEIG 3
      WENN Feld[MailREMWest:Boolean] Equal True
        MAIL an=[Konto:buero\g940570] cc=[Konto:buero\z251479] bcc=[]
             Betreff: Info-Allgemein-BT&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld
    ZWEIG 4
      WENN Feld[MailREMMitte:Boolean] Equal True
        MAIL an=[Konto:buero\g940575] cc=[Konto:buero\z251479] bcc=[]
             Betreff: Info-Allgemein-BT&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld
    ZWEIG 5
      WENN Feld[MailREMNord:Boolean] Equal True
        MAIL an=[Konto:buero\g940576] cc=[Konto:buero\z251479] bcc=[]
             Betreff: Info-Allgemein-BT&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld
    ZWEIG 6
      WENN Feld[MailZEM:Boolean] Equal True
        MAIL an=[Konto:buero\f001458, Konto:buero\f001457] cc=[Konto:buero\z631217] bcc=[]
             Betreff: Info-Allgemein-BT&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "Info-Allgemein" der Betrieblichen Kommunikation wurde folgende Meldung geändert. {Feld:Category} KUNDEN-INFO notwendig? {Feld:KI} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {F
    ZWEIG 7
      WENN Feld[MailBT:Boolean] Equal True
        MAIL an=[Konto:buero\z249808] cc=[Konto:buero\z248358] bcc=[Konto:buero\z643139]
             Betreff: Info-Allgemein-TEPOS&nbsp;** {{Feld:Title}}&nbsp;** Änderung
             Text: &lt;body bgcolor="#99FF66"&gt; In der "TEPOS-Info" wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Description} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {Feld:EndDate}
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
- `Bedingung_-_Mail-TEPOS_ist_Ja`
- `E-Mail_senden_-_an_z249808`
- `Element_aktualisieren_-_Änderungs-Mail`
- `Elementdaten_nachführen_-_Änderungs-Mail`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
