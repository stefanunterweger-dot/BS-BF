# BS-BF | BT/TS | CC_Info | WF_CC-Info_Mail-Ändern

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | CC_Info |
| Ursprung | Nintex-Workflow „WF_CC-Info_Mail-Ändern“ |
| Kundenstatus | grün |
| Start | beim Ändern |
| Aktionen | 35 |
| Flow-ID | `4d3763d2-ea07-5a15-a06c-ceac615bc69a` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (Aenderungsmail, MailAPP, MailBT, MailCMN, MailCORE, MailVCC, Mail_TWA) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, Datum, Detail_x002d_Info, Server, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailBT:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info ***&nbsp; {{Feld:Title}}
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[Mail_TWA:Choice] Equal "Ja")
  MAIL an=[Konto:buero\z269343, Konto:buero\z193948] cc=[] bcc=[]
       Betreff: *** CC-Info ***&nbsp; {{Feld:Title}} SM
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailCORE:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-CORE-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info ***&nbsp; {{Feld:Title}} CORE-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailAPP:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-App-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info ***&nbsp; {{Feld:Title}} APP-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailVCC:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-VCC-Team_Mail] cc=[] bcc=[]
       Betreff: *** CC-Info ***&nbsp; {{Feld:Title}} VCC-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailCMN:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-CMN_Mail] cc=[SP-Gruppe:TE-BN-BF-BT-CMN_Mail_cc] bcc=[]
       Betreff: Windows-Update auf Voxtron Server
       Text: Sg. Kollegen! Am {Feld:Datum} – 04:00 findet wieder ein Windows Update auf den Voxtron Servern lt. CMN statt . Zusatzinfo : {Feld:Detail_x002d_Info} Folgende Systeme werden lt. CMN BK-2025-0577 in diesem Zeitraum zeitweise nicht erreichbar sein bzw. nur eingeschränkt über die Abwurf-Tasten am Appara
FELD SETZEN Aenderungsmail (Choice) = "Nein"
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
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-App-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-VCC-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-CMN_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-CMN_Mail_cc`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-BT_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-TWA_ist_Ja`
- `E-Mail_senden_-_an_z269343_1`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-CORE_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-APP_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-App-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-VCC_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-VCC-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-CMN_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-CMN_Mail`
- `Element_aktualisieren_-_Änderungsmail_Mail-BT_Mail-CORE_Mail-APP_Mail-VCC_Mail-T`
- `Elementdaten_nachführen_-_Änderungsmail_Mail-BT_Mail-CORE_Mail-APP_Mail-VCC_Mail`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
