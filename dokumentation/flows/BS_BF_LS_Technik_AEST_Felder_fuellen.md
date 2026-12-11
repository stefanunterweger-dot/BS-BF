# BS-BF | LS/Technik | AEST | Felder_fuellen

| | |
|---|---|
| Unterweb | LS/Technik |
| Liste | AEST |
| Ursprung | SPD2010-Workflow „Felder_fuellen“ |
| Kundenstatus | grün |
| Start | beim Erstellen und Ändern |
| Aktionen | 13 |
| Flow-ID | `c8562898-4964-517c-9e48-50975c5500d5` |

## Hinweise zur Umsetzung

- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): EndDate, EventDate.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[Mitarbeiter:?] NotIsEmpty ""
  PROTOKOLL "Kategorie = nicht leer; Berechnung wird gestartet"
  ELEMENT AKTUALISIEREN aktuelles: Title=Feld[Category:?]; Location=Feld[Mitarbeiter:?]
  PROTOKOLL "Ort: '{Feld:Mitarbeiter}'; Titel: '{Feld:Category}'
"
SONST
  PROTOKOLL "Kategorie = leer; Berechnung nicht gestartet"
BEENDEN "Workflow abgeschlossen"
```

## Aktionen im Flow

- `Versuch_-_Hauptablauf`
- `Bedingung_-_Mitarbeiter_ist_nicht_leer`
- `Element_aktualisieren_-_Titel_Ort`
- `Beenden_-_Workflow_abgeschlossen`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
