# BS-BF | Entstoermanagement/REM | Bereitschaft West | Bereitschaftsdatenplege West

| | |
|---|---|
| Unterweb | Entstoermanagement/REM |
| Liste | Bereitschaft West |
| Ursprung | SPD2010-Workflow „Bereitschaftsdatenplege West“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 9 |
| Flow-ID | `87112e7e-d342-52aa-91a4-78cb76cc4227` |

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
