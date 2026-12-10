# BS-BF | BT/TS/FAQAllgemein | Beiträge | NWF_FAQ_Mail

| | |
|---|---|
| Unterweb | BT/TS/FAQAllgemein |
| Liste | Beiträge |
| Ursprung | Nintex-Workflow „NWF_FAQ_Mail“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 8 |
| Flow-ID | `e3275337-647a-58c8-bd37-f40c9142a3ad` |

## Hinweise zur Umsetzung

- keine

## Ursprüngliche Logik (vereinfachte Darstellung)

```
MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team] cc=[] bcc=[]
     Betreff: *** FAQ für SZ-Betriebstelefonie&nbsp;***
     Text: Link zur Info {Feld:Title} {Feld:Body} Ansprechpartner : {InitiatorsDisplayName} am {Feld:Modified}
```

## Aktionen im Flow

- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team`
- `Fehler_-_Behandlung`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
