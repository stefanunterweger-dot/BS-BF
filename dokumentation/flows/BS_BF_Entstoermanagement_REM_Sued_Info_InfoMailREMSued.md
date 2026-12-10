# BS-BF | Entstoermanagement | REM_Sued_Info | InfoMailREMSued

| | |
|---|---|
| Unterweb | Entstoermanagement |
| Liste | REM_Sued_Info |
| Ursprung | SPD2010-Workflow „InfoMailREMSued“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 9 |
| Flow-ID | `0a452b30-7dd7-589e-8f89-dfb100774775` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).

## Ursprüngliche Logik (vereinfachte Darstellung)

```
PROTOKOLL "InfoMailREMSued gestartet"
WENN Feld[Title:?] NotIsEmpty ""
  PROTOKOLL "Bedingung erfuellt: Info != leer"
  MAIL an=[Mail:hans.waldner@oebb.at, Mail:thomas.angermann@oebb.at, Mail:bernhard.kronig@oebb.at, Mail:peter.potocnik@oebb.at, Konto:buero\z253251, Konto:buero\z275958, Konto:buero\z225752] cc=[] bcc=[]
       Betreff: REM_Sued_Info {Feld:Title}
       Text: REM {Feld:Title} wurde geändert. INFO: {Feld:Title} DETAIL Info: {Feld:Detail_x002d_Info} Zuletzt geändert {Feld:Modified} von {Feld:Editor}.
  PROTOKOLL "Mail versendet"
BEENDEN "WF beendet"
```

## Aktionen im Flow

- `Versuch_-_Hauptablauf`
- `Bedingung_-_Info_ist_nicht_leer`
- `E-Mail_senden_-_an_hans.waldner_oebb.at_6`
- `Beenden_-_Workflow_abgeschlossen`
- `Fehler_-_Behandlung`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
