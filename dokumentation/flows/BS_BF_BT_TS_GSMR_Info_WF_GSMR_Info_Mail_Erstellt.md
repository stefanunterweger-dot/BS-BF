# BS-BF | BT/TS | GSMR_Info | WF_GSMR-Info_Mail-Erstellt

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | GSMR_Info |
| Ursprung | Nintex-Workflow „WF_GSMR-Info_Mail-Erstellt“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 12 |
| Flow-ID | `162825f9-8e50-5e82-a440-f2594951adcf` |

## Hinweise zur Umsetzung

- keine

## Ursprüngliche Logik (vereinfachte Darstellung)

```
MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
     Betreff: *** GSMR-Info ***&nbsp; {{Feld:Title}}
     Text: Link zur Info {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Termin} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
