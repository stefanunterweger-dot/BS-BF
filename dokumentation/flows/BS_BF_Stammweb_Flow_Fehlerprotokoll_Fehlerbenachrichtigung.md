# BS-BF | (Stammweb) | Flow-Fehlerprotokoll | Fehlerbenachrichtigung

| | |
|---|---|
| Unterweb | (Stammweb) |
| Liste | Flow-Fehlerprotokoll |
| Ursprung | neu-Workflow „Fehlerbenachrichtigung“ |
| Kundenstatus | zusätzlich |
| Start | nach Zeitplan (alle 15 Minuten) |
| Aktionen | 8 |
| Flow-ID | `d8b0acef-3431-580b-b6f6-81038f21cb7e` |

## Hinweise zur Umsetzung

- Zusätzlicher Flow ohne Gegenstück in SharePoint 2016 (Kundenwunsch).
- Sammelflow nach Zeitplan: eine Mail je Lauf (keine Mailflut bei Massenfehlern); läuft regelmäßig und wird daher nicht wegen fehlender Auslöseraktivität abgeschaltet.
- Gemeldet werden nur Einträge des Dienstkontos (bsbf_DienstkontoEMail); alle Werte HTML-maskiert, Links nur für https-Adressen.
- Schreibt eigene Fehler bewusst nicht ins Fehlerprotokoll (sonst Endlosschleife bei Mailfehlern). Scheitert er 14 Tage lang, schaltet Power Automate ihn ab – Mitbesitzer mit gelesenem Postfach eintragen (erhält die Warnmails).

## Ursprüngliche Logik (vereinfachte Darstellung)

```
ALLE 15 MINUTEN
  Einträge mit Benachrichtigt = Nein abrufen (höchstens 100)
  WENN Einträge vorhanden UND bsbf_FehlerEmpfaenger nicht leer
    nur Einträge des Dienstkontos
    WENN welche vorhanden: SAMMELMAIL an bsbf_FehlerEmpfaenger (Tabelle)
    alle abgerufenen Einträge: Benachrichtigt = Ja
```

## Aktionen im Flow

- `Neue_Fehlereinträge_abrufen`
- `Bedingung_-_neue_Einträge_und_Fehler-Empfänger_hinterlegt`
- `Einträge_des_Dienstkontos_auswählen`
- `Bedingung_-_Einträge_des_Dienstkontos_vorhanden`
- `Tabellenzeilen_erstellen`
- `Fehlerbenachrichtigung_senden`
- `Für_jeden_Eintrag`
- `Eintrag_als_benachrichtigt_markieren`
