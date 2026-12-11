# BS-BF | BT/TS | GSMR_Info | WF_GSMR-Info_Mail-Ändern

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | GSMR_Info |
| Ursprung | Nintex-Workflow „WF_GSMR-Info_Mail-Ändern“ |
| Kundenstatus | grün |
| Start | beim Ändern |
| Aktionen | 20 |
| Flow-ID | `dd344ea5-39f5-5cfa-8433-4522d5ca5538` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (Aenderungsmail) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, Detailinfo, Termin, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[Aenderungsmail:Choice] Equal "Ja"
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
       Betreff: *** GSMR-Info&nbsp;***&nbsp; {{Feld:Title}}
       Text: Link zur Info {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Termin} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_Änderungsmail_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Element_aktualisieren_-_Änderungsmail`
- `Elementdaten_nachführen_-_Änderungsmail`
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
