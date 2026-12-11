# BS-BF | GSMR/TS | Info Intern | WF-Nintex_InfoIntern_Mail_Ändern

| | |
|---|---|
| Unterweb | GSMR/TS |
| Liste | Info Intern |
| Ursprung | Nintex-Workflow „WF-Nintex_InfoIntern_Mail_Ändern“ |
| Kundenstatus | grün |
| Start | beim Ändern |
| Aktionen | 23 |
| Flow-ID | `ecb656b3-701c-5b08-b5e5-84ddca20ec83` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder werden im Ablauf geschrieben und danach wieder gelesen (Aenderungsmail, Description) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): EndDate, EventDate, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN Description (Note) = Feld[Editor:User]
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[_UIVersionString:Text] NotEqual "1.0")
  WENN Feld[Mail_x002d_BT:Boolean] Equal True
    MAIL an=[SP-Gruppe:BS-TBF-GSMR-Team] cc=[] bcc=[]
         Betreff: Info-Intern-GSMR&nbsp;** {{Feld:Title}}&nbsp;** Änderung
         Text: &lt;body bgcolor="#CCFFFF"&gt; In der "Info-Intern" von GSMR wurde folgende Meldung geändert. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {Feld:EndDa
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `SharePoint-Gruppe_abrufen_-_BS-TBF-GSMR-Team`
- `Element_aktualisieren_-_Comments`
- `Elementdaten_nachführen_-_Comments`
- `Bedingung_-_Änderungs-Mail_ist_Ja_und_Version_ist_nicht_1.0`
- `Bedingung_-_Mail-GSMR_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_BS-TBF-GSMR-Team`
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
