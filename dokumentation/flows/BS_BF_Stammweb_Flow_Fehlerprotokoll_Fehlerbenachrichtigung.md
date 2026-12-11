# BS-BF | (Stammweb) | Flow-Fehlerprotokoll | Fehlerbenachrichtigung

| | |
|---|---|
| Unterweb | (Stammweb) |
| Liste | Flow-Fehlerprotokoll |
| Ursprung | neu-Workflow „Fehlerbenachrichtigung“ |
| Kundenstatus | zusätzlich |
| Start | beim Erstellen |
| Aktionen | 2 |
| Flow-ID | `d8b0acef-3431-580b-b6f6-81038f21cb7e` |

## Hinweise zur Umsetzung

- Zusätzlicher Flow ohne Gegenstück in SharePoint 2016 (Kundenwunsch).
- Schreibt eigene Fehler bewusst nicht ins Fehlerprotokoll (sonst Endlosschleife bei Mailfehlern); Fehler dieses Flows sind nur im Ausführungsverlauf sichtbar.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
NEUER EINTRAG in Fehlerprotokoll-Liste (Stamm-Websitesammlung)
  WENN bsbf_FehlerEmpfaenger nicht leer
    MAIL an bsbf_FehlerEmpfaenger: Flow, Zeitpunkt, Unterweb, Liste, Fehlermeldung, Links
```

## Aktionen im Flow

- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlerbenachrichtigung_senden`
