# BS-BF | BT/TS | Störungshilfe | WF_Stoerungshilfe_Mail_ändern

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | Störungshilfe |
| Ursprung | Nintex-Workflow „WF_Stoerungshilfe_Mail_ändern“ |
| Start | beim Ändern |
| Aktionen | 9 |
| Flow-ID | `924d1596-5d49-5ef2-9735-fcea497a8442` |

## Hinweise zur Umsetzung

- keine

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[Aenderungsmail:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
       Betreff: **Störungshilfe BK** {{Feld:Title}}
       Text: Link zur Info {Feld:Title} {Feld:Fehlerbeschreibung} Lösung: {Feld:L_x00f6_sung} Ansprechpartner : {InitiatorsDisplayName} am {Feld:Modified}
```

## Aktionen im Flow

- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Fehler_-_Behandlung`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
