# BS-BF | BT/TS | MX_Info | WF_MX-Info_Mail-Ändern

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | MX_Info |
| Ursprung | Nintex-Workflow „WF_MX-Info_Mail-Ändern“ |
| Kundenstatus | grün |
| Start | beim Ändern |
| Aktionen | 30 |
| Flow-ID | `f09f0de6-639a-556e-a210-059b126dba7c` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (Aenderungsmail, MailAPP, MailBT, MailVCC) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, Datum, Detail_x002d_Info, Mail_x002d_NM, Mail_x002d_TWA, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailBT:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
       Betreff: *** MX-Info ***&nbsp; {{Feld:Title}} BK-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[Mail_x002d_TWA:Choice] Equal "Ja")
  MAIL an=[Konto:buero\z269343] cc=[] bcc=[]
       Betreff: *** MX-Info ***&nbsp; {{Feld:Title}} TWA
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailAPP:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-App-Team_Mail] cc=[] bcc=[]
       Betreff: *** MX-Info ***&nbsp; {{Feld:Title}} APP-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[MailVCC:Choice] Equal "Ja")
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-Z-CORE-Team_Mail] cc=[] bcc=[]
       Betreff: *** MX-Info ***&nbsp; {{Feld:Title}} CORE-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
WENN (Feld[Aenderungsmail:Choice] Equal "Ja" UND Feld[Mail_x002d_NM:Choice] Equal "Nein")
  MAIL an=[Konto:buero\f001458, Konto:buero\f001457] cc=[Konto:buero\z631217] bcc=[]
       Betreff: *** MX-Info ***&nbsp; {{Feld:Title}} NM-Team
       Text: Link zur Info {Feld:Title} {Feld:Detail_x002d_Info} Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Ansprechpartner: {Feld:Ansprechpartner} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
FELD SETZEN Aenderungsmail (Choice) = "Nein"
FELD SETZEN MailBT (Choice) = "Nein"
FELD SETZEN MailAPP (Choice) = "Nein"
FELD SETZEN MailVCC (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-App-Team_Mail`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-BK_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-TWA_ist_Ja`
- `E-Mail_senden_-_an_z269343`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-APP_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-App-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-CORE_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-Z-CORE-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja_und_Mail-NM_ist_Nein`
- `E-Mail_senden_-_an_f001458_1`
- `Element_aktualisieren_-_Änderungsmail_Mail-BK_Mail-APP_Mail-CORE`
- `Elementdaten_nachführen_-_Änderungsmail_Mail-BK_Mail-APP_Mail-CORE`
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
