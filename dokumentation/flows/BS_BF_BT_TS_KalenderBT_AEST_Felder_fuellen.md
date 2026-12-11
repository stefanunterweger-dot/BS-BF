# BS-BF | BT/TS/KalenderBT | AEST | Felder_fuellen

| | |
|---|---|
| Unterweb | BT/TS/KalenderBT |
| Liste | AEST |
| Ursprung | SPD2010-Workflow „Felder_fuellen“ |
| Kundenstatus | grün |
| Start | beim Erstellen und Ändern |
| Aktionen | 15 |
| Flow-ID | `ce8773e0-a1fe-50b9-8a5a-e56a0488a67b` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder werden im Ablauf geschrieben und danach wieder gelesen (Location) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): EndDate, EventDate.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[Location:?] IsEmpty ""
  PROTOKOLL "Ort = leer; WF gestarted"
  ELEMENT AKTUALISIEREN aktuelles: Title=Feld[Category:?]; Location=Feld[Mitarbeiter:?]
  BEENDEN "Ort: '{Feld:Location}'; Titel: '{Feld:Title}' gesetzt"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Bedingung_-_Ort_ist_leer`
- `Element_aktualisieren_-_Titel_Ort`
- `Elementdaten_nachführen_-_Titel_Ort`
- `Beenden_-_Workflow_abgeschlossen`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
