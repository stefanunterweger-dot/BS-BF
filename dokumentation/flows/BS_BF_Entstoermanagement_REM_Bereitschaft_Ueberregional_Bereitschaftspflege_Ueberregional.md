# BS-BF | Entstoermanagement/REM | Bereitschaft Überregional | Bereitschaftspflege Überregional

| | |
|---|---|
| Unterweb | Entstoermanagement/REM |
| Liste | Bereitschaft Überregional |
| Ursprung | SPD2010-Workflow „Bereitschaftspflege Überregional“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 9 |
| Flow-ID | `63fab011-9402-558c-8eb8-f8f6a4e212ee` |

## Hinweise zur Umsetzung

- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): BereitschaftPerson, Bereitschaftsart, EndDate, EventDate.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN Title (None) = "{Feld:BereitschaftPerson} {Feld:BereitschaftPerson_x003a_Mobilte}"
FELD SETZEN Location (None) = "{Feld:Bereitschaftsart}"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktualisieren_-_Titel_Location`
- `Elementdaten_nachführen_-_Titel_Location`
- `Fehler_-_Behandlung`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
