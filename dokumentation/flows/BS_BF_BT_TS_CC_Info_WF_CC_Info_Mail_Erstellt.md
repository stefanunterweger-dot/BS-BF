# BS-BF | BT/TS | CC_Info | WF_CC-Info_Mail-Erstellt

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | CC_Info |
| Ursprung | Nintex-Workflow „WF_CC-Info_Mail-Erstellt“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 31 |
| Flow-ID | `cc863284-9b70-542a-9473-1a0d126b6fa9` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (MailAPP, MailBT, MailCMN, MailCORE, MailVCC, Mail_TWA) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Aenderungsmail, Ansprechpartner, Datum, Detail_x002d_Info, Server, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[MailBT:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info&nbsp;***&nbsp; {{Feld:Title}}
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[Mail_TWA:Choice] Equal "Ja"
  MAIL an=[Konto:buero\z269343, Konto:buero\z193948] cc=[] bcc=[]
       Betreff: *** CC-Info&nbsp;***&nbsp; {{Feld:Title}} SM
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[MailCORE:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-CORE-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info&nbsp;***&nbsp; {{Feld:Title}} CORE-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[MailAPP:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-App-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info&nbsp;***&nbsp; {{Feld:Title}} APP-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[MailVCC:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-VCC-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info&nbsp;***&nbsp; {{Feld:Title}} VCC-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[MailCMN:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-CMN_Mail] cc=[SP-Gruppe:TE-BN-BF-BT-CMN_Mail_cc] bcc=[]
       Betreff: Windows-Update auf Voxtron Server
       Text: Am {Feld:Datum} – 04:00 findet wieder ein Windows Update auf den Voxtron Servern lt. CMN statt . Zusatzinfo : {Feld:Detail_x002d_Info} Folgende Systeme werden lt. CMN BK-2026-0577 in diesem Zeitraum zeitweise nicht erreichbar sein bzw. nur eingeschränkt über die Abwurf-Tasten am Apparat erreichbar s
  PROTOKOLL "Mail über TE-BN-BF-BT-CMN_Mail und TE-BN-BF-BT-CMN_Mail_cc versendet"
FELD SETZEN MailBT (Choice) = "Nein"
FELD SETZEN MailCORE (Choice) = "Nein"
FELD SETZEN MailAPP (Choice) = "Nein"
FELD SETZEN MailVCC (Choice) = "Nein"
FELD SETZEN Mail_TWA (Choice) = "Nein"
FELD SETZEN MailCMN (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-App-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-VCC-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-CMN_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-CMN_Mail_cc`
- `Bedingung_-_Mail-BT_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_Mail-TWA_ist_Ja`
- `E-Mail_senden_-_an_z269343_1`
- `Bedingung_-_Mail-CORE_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `Bedingung_-_Mail-APP_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-App-Team_Mail`
- `Bedingung_-_Mail-VCC_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-VCC-Team_Mail`
- `Bedingung_-_Mail-CMN_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-CMN_Mail`
- `Element_aktualisieren_-_Mail-BT_Mail-CORE_Mail-APP_Mail-VCC_Mail-TWA_Mail-CMN`
- `Elementdaten_nachführen_-_Mail-BT_Mail-CORE_Mail-APP_Mail-VCC_Mail-TWA_Mail-CMN`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
