# BS-BF | BT/TS | Störungshilfe | WF_Stoerungshilfe_Mail_erstellt

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | Störungshilfe |
| Ursprung | Nintex-Workflow „WF_Stoerungshilfe_Mail_erstellt“ |
| Kundenstatus | orange |
| Start | beim Erstellen |
| Aktionen | 11 |
| Flow-ID | `99ad247c-d9a8-5261-a9f8-ced4caaf71ad` |

## Hinweise zur Umsetzung

- keine

## Ursprüngliche Logik (vereinfachte Darstellung)

```
MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
     Betreff: ** Störungshilfe&nbsp;BK** {{Feld:Title}}
     Text: Link zur Info {Feld:Title} {Feld:Fehlerbeschreibung} Lösung: {Feld:L_x00f6_sung} Ansprechpartner : {InitiatorsDisplayName} am {Feld:Modified}
```

## Aktionen im Flow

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
