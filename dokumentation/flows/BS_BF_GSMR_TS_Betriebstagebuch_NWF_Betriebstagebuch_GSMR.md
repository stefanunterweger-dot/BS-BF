# BS-BF | GSMR/TS | Betriebstagebuch | NWF_Betriebstagebuch_GSMR

| | |
|---|---|
| Unterweb | GSMR/TS |
| Liste | Betriebstagebuch |
| Ursprung | Nintex-Workflow „NWF_Betriebstagebuch_GSMR“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 19 |
| Flow-ID | `f5a5b1b1-67a3-5570-b49e-5f1437e0ca58` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder werden im Ablauf geschrieben und danach wieder gelesen (aenderungamail) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Anforderer, Datum, MA, Standort, Was, Zeit, _x0054_yp1.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
WENN Feld[aenderungamail:Choice] Equal "Ja"
  WENN Feld[aenderungamail:Choice] Equal "Ja"
    MAIL an=[SP-Gruppe:BS-TBF-GSMR-Team] cc=[] bcc=[]
         Betreff: Änderung im Betriebstagebuch
         Text: &lt;body bgcolor="#99FF66"&gt; Im {ListName} von GSMR wurde ein Änderung durchgeführt. Änderung ***************************************** *** {Feld:_x0054_yp1} *** {Feld:Datum} {Feld:Zeit} ***************************************** Ort: {Feld:Standort} Tätigkeit: {Feld:Was} am {Feld:Modified} von {In
SONST
  WENN Feld[aenderungamail:Choice] Equal "Nein"
    MAIL an=[SP-Gruppe:BS-TBF-GSMR-Team] cc=[] bcc=[]
         Betreff: Neuer Eintrag im Betriebstagebuch
         Text: &lt;body bgcolor="#99FF66"&gt; Im {ListName} von GSMR wurde ein neuer Eintrag gemacht. Erstellt ***************************************** *** {Feld:_x0054_yp1} *** {Feld:Datum} {Feld:Zeit} ***************************************** Ort: {Feld:Standort} Tätigkeit: {Feld:Was} am {Feld:Created} von {Ini
PARALLEL (2 Zweige)
  ZWEIG 1
  ZWEIG 2
FELD SETZEN aenderungamail (Choice) = "Ja"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `SharePoint-Gruppe_abrufen_-_BS-TBF-GSMR-Team`
- `Bedingung_-_Änderungsmail_ist_Ja`
- `Bedingung_-_Änderungsmail_ist_Ja_2`
- `E-Mail_senden_-_an_SP-Gruppe_BS-TBF-GSMR-Team`
- `Bedingung_-_Änderungsmail_ist_Nein`
- `E-Mail_senden_-_an_SP-Gruppe_BS-TBF-GSMR-Team_2`
- `Element_aktualisieren_-_Änderungsmail`
- `Elementdaten_nachführen_-_Änderungsmail`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
