# BS-BF | BT/TS | MFD_Info | NWF_MFD-Info_Mail-Ändern

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | MFD_Info |
| Ursprung | Nintex-Workflow „NWF_MFD-Info_Mail-Ändern“ |
| Kundenstatus | grün |
| Start | beim Ändern |
| Aktionen | 46 |
| Flow-ID | `37b410a1-b1c0-5931-a623-f92d426486f2` |

## Hinweise zur Umsetzung

- Startoptionen laut Nintex-Workflow (bedingter Start) übernommen: Erstellen=False, Ändern=True (SharePoint-Zuordnung: Erstellen=False, Ändern=False).
- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder werden im Ablauf geschrieben und danach wieder gelesen (Aenderungsmail) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, Datum, Detailinfo, Infotype, Server, Title.

## Vollständige Notizen (im Flow auf 256 Zeichen gekürzt)

- **E-Mail senden - an z221992 20**: Original-Empfänger: An=buero\z221992, buero\z212578, buero\z248283, buero\z228678, buero\z204678, buero\z237681, buero\z270186, buero\z640726, org\z263656, buero\z403809, buero\z202778, buero\z205682, buero\g510005, buero\bfzv-beko, buero\g940642, buero\g800170, buero\g512129, buero\g510610, buero\z222465, buero\z206862, buero\z414546; Cc=org\z401495a, buero\z268024, buero\z214094, buero\z643139, buero\z165169, buero\z442867, buero\z215978, buero\z267357, buero\f001459, buero\g940572, buero\g940571, buero\g940570, buero\g940575, buero\g940576, buero\z240300, buero\z202724, buero\z627342, buero\z603817, buero\z426236, buero\z422318, buero\z252030, buero\z225752, buero\z278823, buero\z219900, buero\z425133, buero\z250974, buero\z216651
- **E-Mail senden - an z228678 3**: Original-Empfänger: An=buero\z228678, buero\bfzv-beko, buero\g512129, buero\z204678; Cc=org\z401495a, buero\z268024, buero\z214094, buero\z643139, buero\z165169, buero\z215978, buero\z442867, buero\z267357, buero\g940571, buero\f001459, buero\z422318, buero\z252030, buero\z225752
- **E-Mail senden - an z237681 3**: Original-Empfänger: An=buero\z237681, buero\z270186, buero\g940642, buero\z414546; Cc=org\z401495a, buero\z268024, buero\z214094, buero\z643139, buero\z165169, buero\z215978, buero\z442867, buero\z267357, buero\g940572, buero\f001459, buero\z240300, buero\z202724, buero\z627342, buero\z603817, buero\z426236
- **E-Mail senden - an z640726 2**: Original-Empfänger: An=buero\z640726, buero\g510610, buero\z403809; Cc=org\z401495a, buero\z268024, buero\z214094, buero\z643139, buero\z165169, buero\z215978, buero\z442867, buero\z267357, buero\f001459, buero\g940572, buero\z240300, buero\z202724, buero\z627342, buero\z603817, buero\z426236
- **E-Mail senden - an g800170 2**: Original-Empfänger: An=buero\g800170, buero\z202778, buero\z205682; Cc=org\z401495a, buero\z268024, buero\z214094, buero\z643139, buero\z165169, buero\z215978, buero\z442867, buero\z267357, buero\g940575, buero\f001459, buero\z219900, buero\z425133, buero\z250974

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[Aenderungsmail:Choice] Equal "Ja"
  WARTEN 1 Minuten
  FELD SETZEN Aenderungsmail (Choice) = "Nein"
  PROTOKOLL "Änderungsmail = Ja"
  PARALLEL (8 Zweige)
    ZWEIG 1
      MAIL an=[Konto:buero\g940576, Konto:buero\g940572, Konto:buero\g940571, Konto:buero\g940575, Konto:buero\g940570, Konto:buero\f001459] cc=[Konto:buero\z240285, Konto:buero\z249996] bcc=[]
           Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp; Betriebstelefonie ***
           Text: Link zur Info {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
      PROTOKOLL "ZEM,REM >>> versendet ja"
    ZWEIG 2
      WENN Feld[MailBfzLeiter:Choice] Equal "An alle BFZ-Leiter"
        PROTOKOLL "MailBfzLeiter= {Feld:MailBfzLeiter}"
        MAIL an=[Konto:buero\z221992, Konto:buero\z212578, Konto:buero\z248283, Konto:buero\z228678, Konto:buero\z204678, Konto:buero\z237681, Konto:buero\z270186, Konto:buero\z640726, Konto:org\z263656, Konto:buero\z403809, Konto:buero\z202778, Konto:buero\z205682, Konto:buero\g510005, Konto:buero\bfzv-beko, Konto:buero\g940642, Konto:buero\g800170, Konto:buero\g512129, Konto:buero\g510610, Konto:buero\z222465, Konto:buero\z206862, Konto:buero\z414546] cc=[Konto:org\z401495a, Konto:buero\z268024, Konto:buero\z214094, Konto:buero\z643139, Konto:buero\z165169, Konto:buero\z442867, Konto:buero\z215978, Konto:buero\z267357, Konto:buero\f001459, Konto:buero\g940572, Konto:buero\g940571, Konto:buero\g940570, Konto:buero\g940575, Konto:buero\g940576, Konto:buero\z240300, Konto:buero\z202724, Konto:buero\z627342, Konto:buero\z603817, Konto:buero\z426236, Konto:buero\z422318, Konto:buero\z252030, Konto:buero\z225752, Konto:buero\z278823, Konto:buero\z219900, Konto:buero\z425133, Konto:buero\z250974, Konto:buero\z216651] bcc=[]
             Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp;BS-TBF-BK Allgemein *** ÄNDERUNG
             Text: {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
        PROTOKOLL "MailBfzLeiter >>> versendet ja"
    ZWEIG 3
      WENN Feld[MailBfzLeiter:Choice] Equal "BFZ-Linz"
        PROTOKOLL "MailBfzLeiter= {Feld:MailBfzLeiter}"
        MAIL an=[Konto:buero\z221992, Konto:buero\g510005, Konto:buero\z248283, Konto:buero\z212578] cc=[Konto:org\z401495a, Konto:buero\z268024, Konto:buero\z214094, Konto:buero\z643139, Konto:buero\z165169, Konto:buero\z215978, Konto:buero\z442867, Konto:buero\z267357, Konto:buero\g940576, Konto:buero\f001459, Konto:buero\z216651] bcc=[]
             Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp;BS-TBF-BK Bereich Nord *** ÄNDERUNG
             Text: {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
        PROTOKOLL "MailBfzLeiter >>> versendet ja"
    ZWEIG 4
      WENN Feld[MailBfzLeiter:Choice] Equal "BFZ-Villach"
        PROTOKOLL "MailBfzLeiter= {Feld:MailBfzLeiter}"
        MAIL an=[Konto:buero\z228678, Konto:buero\bfzv-beko, Konto:buero\g512129, Konto:buero\z204678] cc=[Konto:org\z401495a, Konto:buero\z268024, Konto:buero\z214094, Konto:buero\z643139, Konto:buero\z165169, Konto:buero\z215978, Konto:buero\z442867, Konto:buero\z267357, Konto:buero\g940571, Konto:buero\f001459, Konto:buero\z422318, Konto:buero\z252030, Konto:buero\z225752] bcc=[]
             Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp;BS-TBF-BK Bereich Süd *** ÄNDERUNG
             Text: {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
        PROTOKOLL "MailBfzLeiter >>> versendet ja"
    ZWEIG 5
      WENN Feld[MailBfzLeiter:Choice] Equal "BFZ-Wien-Bfz"
        PROTOKOLL "MailBfzLeiter= {Feld:MailBfzLeiter}"
        MAIL an=[Konto:buero\z237681, Konto:buero\z270186, Konto:buero\g940642, Konto:buero\z414546] cc=[Konto:org\z401495a, Konto:buero\z268024, Konto:buero\z214094, Konto:buero\z643139, Konto:buero\z165169, Konto:buero\z215978, Konto:buero\z442867, Konto:buero\z267357, Konto:buero\g940572, Konto:buero\f001459, Konto:buero\z240300, Konto:buero\z202724, Konto:buero\z627342, Konto:buero\z603817, Konto:buero\z426236] bcc=[]
             Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp;BS-TBF-BK Bereich Ost BFZ-Wien *** ÄNDERUNG
             Text: {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
        PROTOKOLL "MailBfzLeiter >>> versendet ja"
    ZWEIG 6
      WENN Feld[MailBfzLeiter:Choice] Equal "BFZ-Wien-Zur"
        PROTOKOLL "MailBfzLeiter= {Feld:MailBfzLeiter}"
        MAIL an=[Konto:buero\z640726, Konto:buero\g510610, Konto:buero\z403809] cc=[Konto:org\z401495a, Konto:buero\z268024, Konto:buero\z214094, Konto:buero\z643139, Konto:buero\z165169, Konto:buero\z215978, Konto:buero\z442867, Konto:buero\z267357, Konto:buero\f001459, Konto:buero\g940572, Konto:buero\z240300, Konto:buero\z202724, Konto:buero\z627342, Konto:buero\z603817, Konto:buero\z426236] bcc=[]
             Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp;BS-TBF-BK Bereich Ost ZUR-Wien *** ÄNDERUNG
             Text: {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
        PROTOKOLL "MailBfzLeiter >>> versendet ja"
    ZWEIG 7
      WENN Feld[MailBfzLeiter:Choice] Equal "BFZ-Salzburg"
        PROTOKOLL "MailBfzLeiter= {Feld:MailBfzLeiter}"
        MAIL an=[Konto:buero\g800170, Konto:buero\z202778, Konto:buero\z205682] cc=[Konto:org\z401495a, Konto:buero\z268024, Konto:buero\z214094, Konto:buero\z643139, Konto:buero\z165169, Konto:buero\z215978, Konto:buero\z442867, Konto:buero\z267357, Konto:buero\g940575, Konto:buero\f001459, Konto:buero\z219900, Konto:buero\z425133, Konto:buero\z250974] bcc=[]
             Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp;BS-TBF-BK Bereich&nbsp;Mitte *** ÄNDERUNG
             Text: {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
        PROTOKOLL "MailBfzLeiter >>> versendet ja"
    ZWEIG 8
      WENN Feld[MailBfzLeiter:Choice] Equal "BFZ-Innsbruck"
        PROTOKOLL "MailBfzLeiter= {Feld:MailBfzLeiter}"
        MAIL an=[Konto:buero\g800031, Konto:buero\z222465, Konto:buero\z206862, Konto:buero\z278823] cc=[Konto:org\z401495a, Konto:buero\z268024, Konto:buero\z214094, Konto:buero\z643139, Konto:buero\z165169, Konto:buero\z215978, Konto:buero\z442867, Konto:buero\z267357, Konto:buero\g940570, Konto:buero\f001459] bcc=[]
             Betreff: *** Aktuelle MFD-Info&nbsp;&nbsp;BS-TBF-BK Bereich&nbsp;West *** ÄNDERUNG
             Text: {Feld:Title} {Feld:Detailinfo} Betrifft: {Feld:Server} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {InitiatorsDisplayName}
        PROTOKOLL "MailBfzLeiter >>> versendet ja"
PROTOKOLL "Änderungsmail NEIN? = {Feld:Aenderungsmail}"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `Bedingung_-_Änderungsmail_ist_Ja`
- `Verzögerung_-_1_Minuten`
- `Element_nach_Wartezeit_neu_abrufen`
- `Elementdaten_nachführen_-_nach_Wartezeit`
- `Bedingung_-_nach_Wartezeit_weiterhin_Änderungsmail_ist_Ja`
- `Element_aktualisieren_-_Änderungsmail`
- `Elementdaten_nachführen_-_Änderungsmail`
- `Empfänger_zuordnen_-_An_g940576_5`
- `E-Mail_senden_-_an_g940576_5`
- `Bedingung_-_Mail-Bfz-Leiter_ist_An_alle_BFZ-Leiter`
- `Empfänger_zuordnen_-_An_z221992_20`
- `Empfänger_zuordnen_-_Cc_z221992_20`
- `E-Mail_senden_-_an_z221992_20`
- `Bedingung_-_Mail-Bfz-Leiter_ist_BFZ-Linz`
- `Empfänger_zuordnen_-_Cc_z221992_3`
- `E-Mail_senden_-_an_z221992_3`
- `Bedingung_-_Mail-Bfz-Leiter_ist_BFZ-Villach`
- `Empfänger_zuordnen_-_Cc_z228678_3`
- `E-Mail_senden_-_an_z228678_3`
- `Bedingung_-_Mail-Bfz-Leiter_ist_BFZ-Wien-Bfz`
- `Empfänger_zuordnen_-_Cc_z237681_3`
- `E-Mail_senden_-_an_z237681_3`
- `Bedingung_-_Mail-Bfz-Leiter_ist_BFZ-Wien-Zur`
- `Empfänger_zuordnen_-_Cc_z640726_2`
- `E-Mail_senden_-_an_z640726_2`
- `Bedingung_-_Mail-Bfz-Leiter_ist_BFZ-Salzburg`
- `Empfänger_zuordnen_-_Cc_g800170_2`
- `E-Mail_senden_-_an_g800170_2`
- `Bedingung_-_Mail-Bfz-Leiter_ist_BFZ-Innsbruck`
- `Empfänger_zuordnen_-_Cc_g800031_3`
- `E-Mail_senden_-_an_g800031_3`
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
