# BS-BF | BT/TS | SSP-Info | NWF-SprSp-Info_Mail

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | SSP-Info |
| Ursprung | Nintex-Workflow „NWF-SprSp-Info_Mail“ |
| Kundenstatus | grün |
| Start | beim Erstellen und Ändern |
| Aktionen | 48 |
| Flow-ID | `6cd4ea8a-6644-59be-8cd5-a7e024ad2403` |

## Hinweise zur Umsetzung

- Startoptionen laut Nintex-Workflow (bedingter Start) übernommen: Erstellen=True, Ändern=True (SharePoint-Zuordnung: Erstellen=True, Ändern=False).
- Liste „SSP-VLC-User“ ist nicht im Export enthalten (kein Workflow) – angenommen im selben Web; Feldtypen unbekannt, Umgebungsvariable prüfen.
- Felder werden im Ablauf geschrieben und danach wieder gelesen (Flag, Mail_x002d_BT, Mail_x002d_Mitte, Mail_x002d_Nord, Mail_x002d_Ost, Mail_x002d_Sued, Mail_x002d_West, Mail_x002d_ZEM, _x00c4_nderungsmail) – Elementdaten werden in der Variable varElement nachgeführt.
- Variable var_Mail_an-1: ungültige Adressteile entfernt: &nbsp
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): Ansprechpartner, Bereich, Datum, Detailinfo, Title.

## Vollständige Notizen (im Flow auf 256 Zeichen gekürzt)

- **Bedingung - … oder Mail-Nord ist Ja**: Original: ((((((Feld[Mail_x002d_BT:Choice] Equal "Ja" ODER Feld[Mail_x002d_ZEM:Choice] Equal "Ja") ODER Feld[Mail_x002d_Ost:Choice] Equal "Ja") ODER Feld[Mail_x002d_Sued:Choice] Equal "Ja") ODER Feld[Mail_x002d_West:Choice] Equal "Ja") ODER Feld[Mail_x002d_Mitte:Choice] Equal "Ja") ODER Feld[Mail_x002d_Nord:Choice] Equal "Ja")

## Ursprüngliche Logik (vereinfachte Darstellung)

```
ELEMENT AKTUALISIEREN aktuelles: GeaendertNamen=Feld[Editor:User]
WENN (Feld[InfoType:Choice] Equal "Passwort-Info" UND Feld[_x00c4_nderungsmail:Choice] Equal "Ja")
  ABFRAGE Liste "SSP-VLC-User" -> Var[var_mailadressen_sammeln]  CAML: <Query><Lists><List Title='SSP-VLC-User' ID='{b514dc3e-647c-4dd3-8d55-86dd3bb1f52d}' /></Lists><ViewFields><FieldRef Name='Mail' /></ViewFields><Where><IsNotNull><FieldRef Name='Mail' /></IsNotNull></Where></Query>
  SAMMLUNG Join Var[var_mailadressen_sammeln] -> Var[var_mailadressen_senden] Trenner=';'
  PROTOKOLL "In var_Mailadressen_senden steht nach dem Collection {Var:var_mailadressen_senden}"
  MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_mailadressen_senden')]}] cc=[] bcc=[]
       Betreff: &nbsp;VLC-Passwort-Info von INFRA.BS-TBF-BK&nbsp;&nbsp;** {{Feld:Title}}&nbsp;**
       Text: Sg. VLC-Administrator Das Passwort für die VLC wurde mit {Feld:Datum} auf {Feld:Detailinfo} geändert. Betrifft: alle Voice Line Cards Geändert am {Feld:Modified} von {InitiatorsDisplayName}
  ELEMENT AKTUALISIEREN aktuelles: gesendetAN="{Var:var_mailadressen_senden}"; GesendetAM="{CurrentDate}"
  PROTOKOLL "Mailversand fertig
In var_Mailadressen_senden steht nach dem Versand  ({Var:var_mailadressen_senden})"
WENN Feld[InfoType:Choice] NotEqual "Passwort-Info"
  WENN ((((((Feld[Mail_x002d_BT:Choice] Equal "Ja" ODER Feld[Mail_x002d_ZEM:Choice] Equal "Ja") ODER Feld[Mail_x002d_Ost:Choice] Equal "Ja") ODER Feld[Mail_x002d_Sued:Choice] Equal "Ja") ODER Feld[Mail_x002d_West:Choice] Equal "Ja") ODER Feld[Mail_x002d_Mitte:Choice] Equal "Ja") ODER Feld[Mail_x002d_Nord:Choice] Equal "Ja")
    WENN Feld[Mail_x002d_BT:Choice] Equal "Ja"
      VAR var_Mail_an-1 (Text) = "&nbsp;VINFRA.BSTBF-BK-App@buero.oebb.at;herbert.klambauer@oebb.at"
      WENN Feld[Mail_x002d_ZEM:Choice] Equal "Ja"
        VAR var_Mail_an-2 (Text) = "bn-nm-basa-turnus.infra-te@oebb.at;bn-nm-bada-turnus.infra-te@oebb.at"
      WENN Feld[Mail_x002d_Ost:Choice] Equal "Ja"
        VAR var_Mail_an-3 (Text) = "BN-EM-Ost.Infra-TE@oebb.at;erich.wolf@oebb.at;Karl.Miko@oebb.at;Martin.Muzatko@oebb.at;Martin.Auer3@oebb.at"
      WENN Feld[Mail_x002d_Sued:Choice] Equal "Ja"
        VAR var_Mail_an-4 (Text) = "BN-EM-Sued.Infra-TE@oebb.at;Franz.Lammer@oebb.at;Walter.Herrnhofer@oebb.at"
      WENN Feld[Mail_x002d_West:Choice] Equal "Ja"
        VAR var_Mail_an-5 (Text) = "BN-EM-West.Infra-TE@oebb.at;Bernhard.Pechtl@oebb.at;Matthias.Schreiner@oebb.at
"
      WENN Feld[Mail_x002d_Mitte:Choice] Equal "Ja"
        VAR var_Mail_an-6 (Text) = "BN-EM-Mitte.Infra-TE@oebb.at;Gernot.Hejlik@oebb.at;Rainer.Feichtinger@oebb.at"
      WENN Feld[Mail_x002d_Nord:Choice] Equal "Ja"
        VAR var_Mail_an-7 (Text) = "BN-EM-Nord.Infra-TE@oebb.at;Gernot.Hejlik@oebb.at;Rainer.Feichtinger@oebb.at"
      MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_Mail_an-1')]}, Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_Mail_an-2')]}, Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_Mail_an-3')]}, Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_Mail_an-4')]}, Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_Mail_an-5')]}, Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_Mail_an-6')]}, Ausdruck:{'r': 'tpl', 'parts': [('var', 'var_Mail_an-7')]}] cc=[] bcc=[]
           Betreff: Sprachspeicher-Info von INFRA.BS-TBF-BK&nbsp;&nbsp;** Bereich&nbsp;{Feld:Bereich} ** {{Feld:Title}}&nbsp;**
           Text: In der "Sprachspeicher-Info" der Betrieblichen Kommunikation wurde folgende Info für den Bereich {Feld:Bereich} erstellt bzw. geändert. ***** {Feld:Title} ***** {Feld:Detailinfo} ***** ***** ***** ***** ***** ***** Betrifft: {Feld:betrifft} Datum: {Feld:Datum} Geändert am {Feld:Modified} von {Initia
      ELEMENT AKTUALISIEREN aktuelles: gesendetAN="{Var:var_Mail_an-1};{Var:var_Mail_an-2};{Var:var_Mail_an-3};{Var:var_Mail_an-4};{Var:var_Mail_an-5};{Var:var_Mail_an-6};{Var:var_Mail_an-7}"; GesendetAM="{CurrentDate}"
      PROTOKOLL "Mail gesendet  Bereich:   {Feld:Bereich}"
ELEMENT AKTUALISIEREN aktuelles: Mail_x002d_BT="Nein"; Mail_x002d_Mitte="Nein"; Mail_x002d_Nord="Nein"; Mail_x002d_Ost="Nein"; Mail_x002d_Sued="Nein"; Mail_x002d_West="Nein"; Mail_x002d_ZEM="Nein"; _x00c4_nderungsmail="Nein"
WENN Feld[Flag:Text] NotEqual "erstellt"
  ELEMENT AKTUALISIEREN aktuelles: Flag="erstellt"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `Element_aktualisieren_-_GeaendertNamen`
- `Elementdaten_nachführen_-_GeaendertNamen`
- `Bedingung_-_InfoType_ist_Passwort-Info_und_Mail-VLC-User_ist_Ja`
- `Elemente_abrufen_-_SSP-VLC-User`
- `Auswählen_-_Mail_aus_var_mailadressen_sammeln`
- `Variable_setzen_-_var_mailadressen_senden`
- `E-Mail_senden_-_an_var_mailadressen_senden`
- `Element_aktualisieren_-_gesendetAN_gesendetAM`
- `Elementdaten_nachführen_-_gesendetAN_gesendetAM`
- `Bedingung_-_InfoType_ist_nicht_Passwort-Info`
- `Bedingung_-_…_oder_Mail-Nord_ist_Ja`
- `Bedingung_-_Mail-BK-APP_ist_Ja`
- `Variable_setzen_-_var_Mail_an-1`
- `Bedingung_-_Mail-NM_ist_Ja`
- `Variable_setzen_-_var_Mail_an-2`
- `Bedingung_-_Mail-Ost_ist_Ja`
- `Variable_setzen_-_var_Mail_an-3`
- `Bedingung_-_Mail-Sued_ist_Ja`
- `Variable_setzen_-_var_Mail_an-4`
- `Bedingung_-_Mail-West_ist_Ja`
- `Variable_setzen_-_var_Mail_an-5`
- `Bedingung_-_Mail-Mitte_ist_Ja`
- `Variable_setzen_-_var_Mail_an-6`
- `Bedingung_-_Mail-Nord_ist_Ja`
- `Variable_setzen_-_var_Mail_an-7`
- `E-Mail_senden_-_an_var_Mail_an-1_6`
- `Element_aktualisieren_-_gesendetAN_gesendetAM_2`
- `Elementdaten_nachführen_-_gesendetAN_gesendetAM_2`
- `Element_aktualisieren_-_Mail-BK-APP_Mail-Mitte_Mail-Nord_Mail-Ost_Mail-Sued_Mail`
- `Elementdaten_nachführen_-_Mail-BK-APP_Mail-Mitte_Mail-Nord_Mail-Ost_Mail-Sued_Ma`
- `Bedingung_-_Flag_ist_nicht_erstellt`
- `Element_aktualisieren_-_Flag`
- `Elementdaten_nachführen_-_Flag`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Fehlgeschlagene_Aktionen_in_Bedingungen_ermitteln`
- `Fehlgeschlagene_Aktionen_ermitteln`
- `Fehlermeldungen_zusammenstellen`
- `Fehler_in_Fehlerprotokoll_schreiben`
- `Bedingung_-_Protokoll_gescheitert_und_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
