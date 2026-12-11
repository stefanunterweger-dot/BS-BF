# BS-BF | BT/TS | Doku BT1 | NWF_Doku_BT1

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | Doku BT1 |
| Ursprung | Nintex-Workflow „NWF_Doku_BT1“ |
| Kundenstatus | orange |
| Start | beim Erstellen und Ändern |
| Aktionen | 26 |
| Flow-ID | `06d5fab9-2698-5c85-9c42-7e0734eaae1d` |

## Hinweise zur Umsetzung

- keine

## Vollständige Notizen (im Flow auf 256 Zeichen gekürzt)

- **Bedingung - … oder Var DokuTyp ist CoCTelDokuTyp**: Original: (((Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Va
- **Bedingung - … oder Var DokuTyp ist CoCTelDokuTyp 2**: Original: (((((Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (SZ-BT)')]}] ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var
- **Bedingung - … oder Var DokuTyp ist CoCTelDokuTyp 3**: Original: ((((Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (KD)')]}]) ODER Var[Va

## Ursprüngliche Logik (vereinfachte Darstellung)

```
VAR Var_DokuTyp (Text) = Feld[CoCTelDokuTyp:Choice]
PARALLEL (2 Zweige)
  ZWEIG 1
    MAIL an=[Konto:buero\z643139] cc=[] bcc=[]
         Betreff: *** Änderung Doku_BT1&nbsp;&nbsp;***&nbsp; ({Feld:FileLeafRef}) Jede Änderung
         Text: &lt;body bgcolor="#66FF99"&gt; Sehr geehrter SPS-Admin! Änderung in {ListName} File {Feld:FileLeafRef} Link zum File Dokuklasse {Feld:Dokumentklassifizierung} Sicherheitsklasse {Feld:CoCTelDokuTyp} URL des Files {ItemUrl} Pdf-Kopie? {Feld:PdfKopie} Mail-Unterdrückung {Feld:MailUnterdr_x00fc_ckung} D
  ZWEIG 2
    WENN ((Feld[PdfKopie:Choice] Equal "Nein" UND Feld[_UIVersionString:Text] Contains ".0") UND Feld[MailUnterdr_x00fc_ckung:Choice] Equal "Nein")
      PARALLEL (3 Zweige)
        ZWEIG 1
          WENN (((Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-V Öffentlich (Extern)')]}])
            WENN Feld[FileLeafRef:File] Contains "GSM-R"
              MAIL an=[SP-Gruppe:TE-BN-BF-BT-GSMR] cc=[Konto:buero\z643139] bcc=[]
                   Betreff: *** Änderung GSM-R-File&nbsp;&nbsp; Betriebstelefonie *** (NOC)
                   Text: &lt;body bgcolor="#CC99FF"&gt; Sg. NOC-Mitarbeiter! Im Share Point (BT) wurde das File {Feld:FileLeafRef} Link zum File von {InitiatorsDisplayName} auf die Version {Feld:_UIVersionString} geändert. Kommentar: {Feld:_CheckinComment} ÖBB-Infrastruktur AG Telematik Betrieb Netze Betriebstelefonie &lt;/
        ZWEIG 2
          WENN (((((Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (SZ-BT)')]}] ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (KD)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-V Öffentlich (Extern)')]}])
            MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
                 Betreff: *** Änderung in der Doku_BT1 (BS-TBF-BK)&nbsp; ***
                 Text: &lt;body bgcolor="#66FF99"&gt; Sehr geehrter BK-Mitarbeiter! Im Share Point (BT) unter Doku BT1 und DokuArt {Feld:CoCTelDokuArt} wurde das File {Feld:FileLeafRef} Link zum File von {InitiatorsDisplayName} auf die Version {Feld:_UIVersionString} geändert. Kommentar: {Feld:_CheckinComment} ÖBB-Infrast
        ZWEIG 3
          WENN ((((Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (KD)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Var_DokuTyp] Equal Listec649e4b3-1ace-4f36-9ab1-5facf65846ba[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-V Öffentlich (Extern)')]}])
            WENN Feld[FileLeafRef:File] NotStartsWith "A_RB"
              MAIL an=[Konto:buero\g940572, Konto:buero\g940571, Konto:buero\g940570, Konto:buero\g940575, Konto:buero\g940576, Konto:buero\f001459] cc=[Konto:buero\z643139] bcc=[]
                   Betreff: *** Änderung in der Doku BT-Info&nbsp;&nbsp; Betriebstelefonie *** (KD+HD)
                   Text: &lt;body bgcolor="#66FF99"&gt; Sehr geehrter Turnus-Mitarbeiter! Im Share Point (ZEM) unter BT Info und DokuArt {Feld:CoCTelDokuArt} wurde das File {Feld:FileLeafRef} Link zum File von {InitiatorsDisplayName} auf die Hauptversion {Feld:_UIVersionString} geändert. Kommentar: {Feld:_CheckinComment} ÖB
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-GSMR`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `Eincheckkommentar_abrufen`
- `Variable_setzen_-_Var_DokuTyp`
- `E-Mail_senden_-_an_z643139`
- `Bedingung_-_…_und_Mail-Unterdrückung_ist_Nein`
- `Bedingung_-_…_oder_Var_DokuTyp_ist_CoCTelDokuTyp`
- `Bedingung_-_Name_enthält_GSM-R`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-GSMR`
- `Bedingung_-_…_oder_Var_DokuTyp_ist_CoCTelDokuTyp_2`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_…_oder_Var_DokuTyp_ist_CoCTelDokuTyp_3`
- `Bedingung_-_Name_beginnt_nicht_mit_A_RB`
- `Empfänger_zuordnen_-_An_g940572_5`
- `E-Mail_senden_-_an_g940572_5`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
