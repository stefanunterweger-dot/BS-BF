# BS-BF | BT/TS | ÖBB-Task | NWF_setOeBBID

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | ÖBB-Task |
| Ursprung | Nintex-Workflow „NWF_setOeBBID“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 7 |
| Flow-ID | `12164acc-69cd-5d65-933b-ba60f9f2f9fe` |

## Hinweise zur Umsetzung

- Startoptionen laut Nintex-Workflow (bedingter Start) übernommen: Erstellen=True, Ändern=True (SharePoint-Zuordnung: Erstellen=True, Ändern=False).
- Liste mit mehr als 12 Nachschlagespalten: Auslöser und Aktualisierung sind über die Ansicht (Umgebungsvariable bsbf_Ansicht_BT_TS_OeBB_Task) auf die benötigten Spalten begrenzt.
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): ArtdesTask, AssignedTo, Bereich, SG_KBC, Title, Versionsart, angefordertvon, betrifft.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
PROTOKOLL "setOeBBID started"
ELEMENT AKTUALISIEREN aktuelles: OeBBID=Feld[ID:Counter]
PROTOKOLL " endet."
```

## Aktionen im Flow

- `Versuch_-_Hauptablauf`
- `Element_aktualisieren_-_OeBBID`
- `Fehler_-_Behandlung`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
