# BS-BF | BT/TS | InfoIntern | WF-Nintex_InfoIntern_Mail_neu

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | InfoIntern |
| Ursprung | Nintex-Workflow „WF-Nintex_InfoIntern_Mail_neu“ |
| Kundenstatus | grün |
| Start | beim Erstellen |
| Aktionen | 18 |
| Flow-ID | `915dae2a-8b3e-5159-93be-28ba8d212593` |

## Hinweise zur Umsetzung

- Felder werden im Ablauf geschrieben und danach wieder gelesen (Description) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, EndDate, EventDate, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN Description (Note) = Feld[Editor:User]
WENN Feld[Mail_x002d_BT:Boolean] Equal True
  MAIL an=[SP-Gruppe:TE-BN-BF-BT-SZ-Team_Mail] cc=[] bcc=[]
       Betreff: Info-Intern-BK&nbsp;&nbsp;** {{Feld:Title}}&nbsp;** Neu
       Text: &lt;body bgcolor="#CCFFFF"&gt; In der "Info-Intern" der Betrieblichen Kommunikation wurde folgende {Feld:Category} erstellt. ***** {Feld:Title} ***** {Feld:Info} ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** Ort: {Feld:Location} Anfangszeit : {Feld:EventDate} Endzeit : {Feld:EndDate} Ansprechpartn
FELD SETZEN Aenderungsmail (Choice) = "Nein"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `SharePoint-Gruppe_abrufen_-_TE-BN-BF-BT-SZ-Team_Mail`
- `Element_aktualisieren_-_Comments`
- `Elementdaten_nachführen_-_Comments`
- `Bedingung_-_Mail-BT_ist_Ja`
- `E-Mail_senden_-_an_SP-Gruppe_TE-BN-BF-BT-SZ-Team_Mail`
- `Element_aktualisieren_-_Änderungs-Mail`
- `Elementdaten_nachführen_-_Änderungs-Mail`
- `Fehler_-_Behandlung`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
