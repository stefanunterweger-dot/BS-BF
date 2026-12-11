# BS-BF | BT/TS | InfoIntern | WF-Nintex_InfoIntern_Mail_Ändern

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | InfoIntern |
| Ursprung | Nintex-Workflow „WF-Nintex_InfoIntern_Mail_Ändern“ |
| Kundenstatus | grün |
| Start | beim Ändern |
| Aktionen | 23 |
| Flow-ID | `ca3abe57-f403-55ab-a04b-74014146874a` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (Aenderungsmail, Description) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, EndDate, EventDate, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN Description (Note) = Feld[Editor:User]
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[_UIVersionString:Text] NotEqual "1.0")
  WENN Feld[Mail_x002d_BT:Boolean] Equal True
    MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
         Betreff: Info-Intern-BK&nbsp;** {{Feld:Title}}&nbsp;** Änderung
         Text: &lt;body bgcolor="#CCFFFF"&gt; In der "Info-Intern" der Betrieblichen Kommunikation wurde folgende {Feld:Category} geändert. *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {Feld:EndDate} Ansprechpartner : {Feld
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `Element_aktualisieren_-_Comments`
- `Elementdaten_nachführen_-_Comments`
- `Bedingung_-_Änderungs-Mail_ist_Ja_und_Version_ist_nicht_1.0`
- `Bedingung_-_Mail-BT_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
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
