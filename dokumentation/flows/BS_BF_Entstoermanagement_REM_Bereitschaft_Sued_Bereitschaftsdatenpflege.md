# BS-BF | Entstoermanagement/REM | Bereitschaft Süd | Bereitschaftsdatenpflege

| | |
|---|---|
| Unterweb | Entstoermanagement/REM |
| Liste | Bereitschaft Süd |
| Ursprung | SPD2010-Workflow „Bereitschaftsdatenpflege“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 9 |
| Flow-ID | `c4ca631a-3ac4-5eeb-84c2-6e0a2f4fe0ea` |

## Hinweise zur Umsetzung

- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): BereitschaftPerson, Bereitschaftsart, EndDate, EventDate.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
FELD SETZEN Location (None) = "{Feld:Bereitschaftsart}"
FELD SETZEN Title (None) = "{Feld:BereitschaftPerson} ({Feld:BereitschaftPerson_x003a_Mobilte} )"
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
