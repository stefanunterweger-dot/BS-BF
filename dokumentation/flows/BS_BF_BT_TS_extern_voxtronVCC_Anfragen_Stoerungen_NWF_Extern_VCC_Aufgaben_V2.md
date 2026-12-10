# BS-BF | BT/TS/extern/voxtronVCC | Anfragen Störungen | NWF_Extern-VCC_Aufgaben_V2

| | |
|---|---|
| Unterweb | BT/TS/extern/voxtronVCC |
| Liste | Anfragen Störungen |
| Ursprung | Nintex-Workflow „NWF_Extern-VCC_Aufgaben_V2“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 20 |
| Flow-ID | `8a38fcd5-dd35-549c-a059-f4abcdf3737a` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder werden im Ablauf geschrieben und danach wieder gelesen (AnsprechpartnerOeBBNamen, OEBBID) – Elementdaten werden in der Variable varElement nachgeführt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): DueDate, Service, Title.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
PROTOKOLL "gestartet"
FELD SETZEN OEBBID (Text) = Feld[ID:Counter]
FELD SETZEN AnsprechpartnerOeBBNamen (Text) = Feld[AssignedTo:UserMulti]
PROTOKOLL "gesetzt?
OeBB-ID:          {Feld:OEBBID}
OeBB: Namen: {Feld:AnsprechpartnerOeBBNamen}"
WENN Feld[Automatisches_x0020_Mail_x003f_:Boolean] Equal True
  PROTOKOLL "Bedingung "ja" erfüllt Mail wird gesendet"
  MAIL an=[Konto:buero\f001294] cc=[] bcc=[]
       Betreff: [ÖBB-INFRA-VCC-Task #{Feld:ID}] {{Feld:Title}} Externe Anfrage/Störung&nbsp;VCC
       Text: Link zur Info ÖBB-ID {Feld:ID} Produkt: {Feld:Produkt} Service: {Feld:Service} Prio: {Feld:Priority} {Feld:Title} Beschreibung {Feld:Body} ToDo`s {Feld:ToDo} Stellungnahme KBC/Voxtron {Feld:StellungnahmeKBC} Lösung: {Feld:Loesung} Status : {Feld:Status} Ansprechpartner ÖBB : {Feld:AnsprechpartnerOeB
       (Anhänge des Elements mitsenden)
  PROTOKOLL "Mail versendet = Ja"
PROTOKOLL "beendet"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `Bedingung_-_Element_hat_Anhänge`
- `Anhänge_abrufen`
- `Für_jeden_Anhang`
- `Anhanginhalt_abrufen`
- `Anhang_zur_Liste_hinzufügen`
- `Element_aktualisieren_-_OEBB-ID_Ansprechpartner_OeBB_Namen`
- `Elementdaten_nachführen_-_OEBB-ID_Ansprechpartner_OeBB_Namen`
- `Bedingung_-_Automatisches_Mail_ist_Ja`
- `E-Mail_senden_-_an_f001294`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
