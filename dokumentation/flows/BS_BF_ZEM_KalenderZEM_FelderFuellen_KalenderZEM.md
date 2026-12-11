# BS-BF | ZEM | KalenderZEM | FelderFuellen-KalenderZEM

| | |
|---|---|
| Unterweb | ZEM |
| Liste | KalenderZEM |
| Ursprung | SPD2010-Workflow „FelderFuellen-KalenderZEM“ |
| Kundenstatus | grün |
| Start | beim Erstellen und Ändern |
| Aktionen | 10 |
| Flow-ID | `b93e8b6d-9b66-5ccf-8da9-fefdea93d90d` |

## Hinweise zur Umsetzung

- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): EndDate, EventDate.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
ELEMENT AKTUALISIEREN aktuelles: Title=Feld[Category:?]
```

## Aktionen im Flow

- `Versuch_-_Hauptablauf`
- `Element_aktualisieren_-_Titel`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
