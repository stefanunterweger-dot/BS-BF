# BS-BF | BT/TS | MX_Info | WF_MX-Info_Mail-Erstellt

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | MX_Info |
| Ursprung | Nintex-Workflow „WF_MX-Info_Mail-Erstellt“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 26 |
| Flow-ID | `683fffa4-41a0-5b29-ab09-6a5f62be297b` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (MailAPP, MailBT, MailVCC, Mail_x002d_NM) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Aenderungsmail, Ansprechpartner, Datum, Detail_x002d_Info, Mail_x002d_TWA, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[MailBT:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
       Betreff: *** MX-Info&nbsp;***&nbsp; {{Feld:Title}} BK-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[Mail_x002d_TWA:Choice] Equal "Ja"
  MAIL an=[Konto:buero\z269343] cc=[] bcc=[]
       Betreff: *** MX-Info&nbsp;***&nbsp; {{Feld:Title}} TWA
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[MailAPP:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-App-Team_Mail] cc=[] bcc=[]
       Betreff: *** MX-Info&nbsp;***&nbsp; {{Feld:Title}} APP-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[MailVCC:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-CORE-Team_Mail] cc=[] bcc=[]
       Betreff: *** MX-Info&nbsp;***&nbsp; {{Feld:Title}} CORE-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN Feld[Mail_x002d_NM:Choice] Equal "Nein"
  MAIL an=[Konto:buero\f001458, Konto:buero\f001457] cc=[Konto:buero\z631217] bcc=[]
       Betreff: *** MX-Info&nbsp;***&nbsp; {{Feld:Title}} NM-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
FELD SETZEN MailBT (Choice) = "Nein"
FELD SETZEN MailAPP (Choice) = "Nein"
FELD SETZEN MailVCC (Choice) = "Nein"
FELD SETZEN Mail_x002d_NM (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-App-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `Bedingung_-_Mail-BK_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_Mail-TWA_ist_Ja`
- `E-Mail_senden_-_an_z269343`
- `Bedingung_-_Mail-APP_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-App-Team_Mail`
- `Bedingung_-_Mail-CORE_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `Bedingung_-_Mail-NM_ist_Nein`
- `E-Mail_senden_-_an_f001458_1`
- `Element_aktualisieren_-_Mail-BK_Mail-APP_Mail-CORE_Mail-NM`
- `Elementdaten_nachführen_-_Mail-BK_Mail-APP_Mail-CORE_Mail-NM`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
