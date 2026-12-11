# BS-BF | GSMR/TS | Doku_GSMR | NWF_Doku_Mail

| | |
|---|---|
| Unterweb | GSMR/TS |
| Liste | Doku_GSMR |
| Ursprung | Nintex-Workflow „NWF_Doku_Mail“ |
| Kundenstatus | orange |
| Start | beim Erstellen und Ändern |
| Aktionen | 16 |
| Flow-ID | `2181c3fe-5f37-5131-89d3-8eef8f375696` |

## Hinweise zur Umsetzung

- keine

## Ursprüngliche Logik (vereinfachte Darstellung)

```
VAR Var_DokuTyp (Text) = Feld[CoCTelDokuTyp:Choice]
PARALLEL (2 Zweige)
  ZWEIG 1
  ZWEIG 2
    WENN Feld[_UIVersionString:Text] Contains ".0"
      MAIL an=[SP-Gruppe:BS-TBF-GSMR-Team] cc=[] bcc=[]
           Betreff: *** Änderung in der Doku_GSMR ***
           Text: &lt;body bgcolor="#66FF99"&gt; Sehr geehrter GSMR-Mitarbeiter! Im Share Point Service unter Doku GSMR und DokuArt {Feld:CoCTelDokuArt} wurde das File {Feld:FileLeafRef} Link zum File von {InitiatorsDisplayName} auf die Version {Feld:_UIVersionString} geändert. Kommentar: {Feld:_CheckinComment} ÖBB-I
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_BS-TBF-GSMR-Team`
- `Eincheckkommentar_abrufen`
- `Variable_setzen_-_Var_DokuTyp`
- `Bedingung_-_Version_enthält_.0`
- `E-Mail_senden_-_an_SP-Gruppe_BS-TBF-GSMR-Team`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
