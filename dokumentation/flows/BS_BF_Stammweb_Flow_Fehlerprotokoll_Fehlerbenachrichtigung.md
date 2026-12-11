# BS-BF | (Stammweb) | Flow-Fehlerprotokoll | Fehlerbenachrichtigung

| | |
|---|---|
| Unterweb | (Stammweb) |
| Liste | Flow-Fehlerprotokoll |
| Ursprung | neu-Workflow „Fehlerbenachrichtigung“ |
| Kundenstatus | zusätzlich |
| Start | nach Zeitplan (alle 15 Minuten) |
| Aktionen | 12 |
| Flow-ID | `d8b0acef-3431-580b-b6f6-81038f21cb7e` |

## Hinweise zur Umsetzung

- Zusätzlicher Flow ohne Gegenstück in SharePoint 2016 (Kundenwunsch).
- Sammelflow nach Zeitplan: eine Mail je Lauf (keine Mailflut bei Massenfehlern); läuft regelmäßig und wird daher nicht wegen fehlender Auslöseraktivität abgeschaltet.
- Inhalte nur für Einträge des Dienstkontos (bsbf_DienstkontoEMail); andere werden in der Mail gezählt, nie still verworfen. Alle Werte HTML-maskiert, Links nur zu Power Automate bzw. zum SharePoint-Host. Höchstens ein Lauf gleichzeitig.
- Eigene Fehler: kurze Direktmail an bsbf_FehlerEmpfaenger (höchstens etwa einmal je Stunde), bewusst kein Eintrag ins Fehlerprotokoll (sonst Endlosschleife). Scheitert er 14 Tage lang, schaltet Power Automate ihn ab – Mitbesitzer mit gelesenem Postfach eintragen.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
ALLE 15 MINUTEN
  Einträge mit Benachrichtigt = Nein abrufen (höchstens 100)
  WENN Einträge vorhanden UND bsbf_FehlerEmpfaenger nicht leer
    SAMMELMAIL an bsbf_FehlerEmpfaenger: Tabelle der Einträge des Dienstkontos,
      Anzahl der Einträge anderer Konten
    danach alle abgerufenen Einträge: Benachrichtigt = Ja
  BEI FEHLER: Direktmail (höchstens etwa stündlich), Lauf fehlgeschlagen
```

## Aktionen im Flow

- `Versuch_-_Benachrichtigung`
- `Neue_Fehlereinträge_abrufen`
- `Bedingung_-_neue_Einträge_und_Fehler-Empfänger_hinterlegt`
- `Einträge_des_Dienstkontos_auswählen`
- `Tabellenzeilen_erstellen`
- `Fehlerbenachrichtigung_senden`
- `Für_jeden_Eintrag`
- `Eintrag_als_benachrichtigt_markieren`
- `Fehler_-_Behandlung`
- `Bedingung_-_Empfänger_hinterlegt_und_erste_Meldung_der_Stunde`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
