# BS-BF | GSMR/TS | Info Intern | WF-Nintex_InfoIntern_Mail_neu

| | |
|---|---|
| Unterweb | GSMR/TS |
| Liste | Info Intern |
| Ursprung | Nintex-Workflow „WF-Nintex_InfoIntern_Mail_neu“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 18 |
| Flow-ID | `8f4449f7-d67b-5050-86e3-c751da5a6521` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder werden im Ablauf geschrieben und danach wieder gelesen (Description) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): EndDate, EventDate, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN Description (Note) = Feld[Editor:User]
WENN Feld[Mail_x002d_BT:Boolean] Equal True
  MAIL an=[SP-Gruppe:BS-TBF-GSMR-Team] cc=[] bcc=[]
       Betreff: Info-Intern-GSMR&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
       Text: &lt;body bgcolor="#CCFFFF"&gt; In der "Info-Intern" von GSMR wurde folgende Meldung erstellt. {Feld:Category} ***************************************** *** {Feld:Title} *** {Feld:Info} ***************************************** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {Feld:EndDa
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_BS-TBF-GSMR-Team`
- `Element_aktualisieren_-_Comments`
- `Elementdaten_nachführen_-_Comments`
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
