# BS-BF | BT/TS | Definierte Abläufe | Wf_Doku_Definierte Abläufe

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | Definierte Abläufe |
| Ursprung | Nintex-Workflow „Wf_Doku_Definierte Abläufe“ |
| Kundenstatus | orange |
| Start | beim Erstellen und Ändern |
| Aktionen | 25 |
| Flow-ID | `576f60df-ca88-5765-a740-c91e4aeb37bb` |

## Hinweise zur Umsetzung

- keine

## Vollständige Notizen (im Flow auf 256 Zeichen gekürzt)

- **Bedingung - … oder Var DokuTyp ist CoCTelDokuTyp**: Original: (((Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Va
- **Bedingung - … oder Var DokuTyp ist CoCTelDokuTyp 2**: Original: (((((Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (SZ-BT)')]}] ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (KD)')]}]) ODER Var
- **Bedingung - … oder Var DokuTyp ist CoCTelDokuTyp 3**: Original: ((((Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (KD)')]}]) ODER Var[Va

## Ursprüngliche Logik (vereinfachte Darstellung)

```
VAR Var_DokuTyp (Text) = Feld[CoCTelDokuTyp:Choice]
PARALLEL (2 Zweige)
  ZWEIG 1
    MAIL an=[Konto:buero\z643139] cc=[] bcc=[]
         Betreff: *** Änderung in den Definierten Abläufen&nbsp;BT *** ({Feld:FileLeafRef}) Jede Änderung
         Text: &lt;body bgcolor="#66FF99"&gt; Sehr geehrter SPS-Admin! Änderung in {ListName} File {Feld:FileLeafRef} Link zum File Durch {InitiatorsDisplayName} auf die Version {Feld:_UIVersionString} Sicherheitsklasse {Feld:CoCTelDokuTyp} DokuKlasse {Feld:Dokumentklassifizierung} DokuUnterArt {Feld:CoCTelDokuUnt
  ZWEIG 2
    WENN (Feld[PdfKopie:Choice] Equal "Nein" UND Feld[_UIVersionString:Text] Contains ".0")
      PARALLEL (3 Zweige)
        ZWEIG 1
          WENN (((Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-V Öffentlich (Extern)')]}])
            WENN Feld[FileLeafRef:File] Contains "GSM-R"
              MAIL an=[SP-Gruppe:TE-BN-BF-BT-GSMR] cc=[Konto:buero\z643139] bcc=[]
                   Betreff: *** Änderung GSM-R-File&nbsp;in den Definierten Abläufen&nbsp;BT &nbsp;*** (NOC)
                   Text: &lt;body bgcolor="#CC99FF"&gt; Sg. NOC-Mitarbeiter! Im Share Point unter definierte Abläufe wurde das File " {Feld:FileLeafRef} " Link zum File von {InitiatorsDisplayName} auf die Version {Feld:_UIVersionString} geändert. Kommentar: {Feld:_CheckinComment} ÖBB-INFRA Bahnsysteme Betriebsführung BSyste
        ZWEIG 2
          WENN (((((Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (SZ-BT)')]}] ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (KD)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-V Öffentlich (Extern)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}])
            MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
                 Betreff: *** Änderung in den Definierten Abläufen&nbsp;BT ***&nbsp; (SZ-BFN-BT)
                 Text: &lt;body bgcolor="#66FF99"&gt; Sehr geehrter BT-Mitarbeiter! Im Share Point unter "BK-Info" unter definierte Abläufe wurde das File " {Feld:FileLeafRef} " Link zum File v on {InitiatorsDisplayName} auf die Hauptversion {Feld:_UIVersionString} geändert. Kommentar: {Feld:_CheckinComment} ÖBB-INFRA Bah
        ZWEIG 3
          WENN ((((Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-II Intern (TE-edit)')]}] ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (TE)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-III Intern (KD)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-IV Konzern (ÖBB)')]}]) ODER Var[Var_DokuTyp] Equal Liste15981f1f-0b7f-4fc8-aec7-871fb89124e5[CoCTelDokuTyp wo CoCTelDokuTyp={'v': 'tpl', 'parts': [('text', 'SK-V Öffentlich (Extern)')]}])
            MAIL an=[Konto:buero\g940572, Konto:buero\g940571, Konto:buero\g940570, Konto:buero\g940575, Konto:buero\g940576, Konto:buero\f001459, SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[Konto:buero\z643139] bcc=[]
                 Betreff: *** Änderung in den Definierten Abläufen&nbsp;BT *** (Turnus)
                 Text: &lt;body bgcolor="#66FF99"&gt; Sehr geehrter Turnus-Mitarbeiter! Im Share Point unter "BK-Info" unter definierte Abläufe wurde das File " {Feld:FileLeafRef} " Link zum File von {InitiatorsDisplayName} auf die Hauptversion {Feld:_UIVersionString} geändert. Kommentar: {Feld:_CheckinComment} ÖBB-INFRA 
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-GSMR`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `Eincheckkommentar_abrufen`
- `Variable_setzen_-_Var_DokuTyp`
- `E-Mail_senden_-_an_z643139`
- `Bedingung_-_Pdf_Kopie_ist_Nein_und_Version_enthält_.0`
- `Bedingung_-_…_oder_Var_DokuTyp_ist_CoCTelDokuTyp`
- `Bedingung_-_Name_enthält_GSM-R`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-GSMR`
- `Bedingung_-_…_oder_Var_DokuTyp_ist_CoCTelDokuTyp_2`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Bedingung_-_…_oder_Var_DokuTyp_ist_CoCTelDokuTyp_3`
- `Empfänger_zuordnen_-_An_g940572_6`
- `E-Mail_senden_-_an_g940572_6`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
