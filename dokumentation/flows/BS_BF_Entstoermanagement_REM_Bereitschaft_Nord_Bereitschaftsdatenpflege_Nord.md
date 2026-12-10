# BS-BF | Entstoermanagement/REM | Bereitschaft Nord | Bereitschaftsdatenpflege Nord

| | |
|---|---|
| Unterweb | Entstoermanagement/REM |
| Liste | Bereitschaft Nord |
| Ursprung | SPD2010-Workflow „Bereitschaftsdatenpflege Nord“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 9 |
| Flow-ID | `51af6340-22f9-5673-9bdc-a7bfb150dbdd` |

## Hinweise zur Umsetzung

- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Bereitschaftart, EndDate, EventDate.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN Location (None) = "{Feld:Bereitschaftart}"
FELD SETZEN Title (None) = "{Feld:BereitschaftPerson} {Feld:BereitschaftPerson_x003a_Mobilte}"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktualisieren_-_Location_Titel`
- `Elementdaten_nachführen_-_Location_Titel`
- `Fehler_-_Behandlung`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
