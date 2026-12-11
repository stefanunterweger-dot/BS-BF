# Umsetzungsregeln Nintex / SharePoint Designer → Power Automate

Diese Regeln setzt `werkzeuge/flow_generator.py` für alle Flows einheitlich um.

## Auslöser

| SharePoint 2016 | Power Automate |
|---|---|
| Start bei Erstellen | SharePoint *Wenn ein Element erstellt wird* (`GetOnNewItems`) |
| Start bei Ändern | *Wenn ein Element erstellt oder geändert wird* (`GetOnUpdatedItems`) mit Auslösebedingung „nicht neu“ (`Created ≠ Modified`) |
| Start bei Erstellen und Ändern | *Wenn ein Element erstellt oder geändert wird* |
| Dokumentbibliothek | entsprechende Dateiauslöser (`GetOnNewFileItems` / `GetOnUpdatedFileItems`) und *Dateieigenschaften aktualisieren* |
| Nintex bedingter Start | Auslösebedingung (gilt nur für die jeweilige Startart) |
| nur manueller Start | Sofort-Flow mit Eingabe *Element-ID* und *Element abrufen* |
| Nintex-Website-Workflow (Zeitplan) | Wiederholung, Standard Mo–Fr 07:00 (`konfiguration/solution.json`) |
| zusätzlicher manueller Start neben Autostart | entfällt (Hinweis auf der Flowseite) |

Bei allen Auslösern mit Änderung gilt zusätzlich: Änderungen durch das Dienstkonto (`bsbf_DienstkontoEMail`)
lösen nicht aus. So kann ein Flow, der das Element selbst aktualisiert, nicht in eine Schleife laufen.
**Folge:** Ändert ein Flow ein Element, starten dadurch auch keine anderen Änderungs-Flows. In SharePoint 2016
konnte ein Workflow andere Workflows auf diese Weise anstoßen.

**Doppelversandschutz:** Flows, die bei Änderung starten, Mails senden und das Element selbst aktualisieren
(typisch: Kennzeichen „Mail gesendet“ setzen), lesen das Element zu Beginn neu (*Element aktuell abrufen*).
Ein Folgelauf sieht so das vom vorherigen Lauf gesetzte Kennzeichen und sendet nicht erneut. Wurde das Element
vor dem Lauf oder während einer Wartezeit gelöscht, endet der Lauf als *Abgebrochen* ohne Fehlermail.
Nach einer Wartezeit wird die umschließende Bedingung (z. B. „MailAnforderer ist Ja“) am neu gelesenen Stand
erneut geprüft; hat ein anderer Lauf das Kennzeichen inzwischen zurückgesetzt, wird nicht noch einmal gesendet. „Geändert von“ (`Editor`) wird weiter
aus der auslösenden Änderung gelesen. Abschaltbar mit `"doppelversandSchutz": false` in `konfiguration/solution.json`.

Bewusst **keine** Auslöser-Parallelität: Sie lässt sich nach dem Einschalten nicht mehr entfernen, senkt die
Aufteilungsgrenze (splitOn) auf 100 Elemente je Abfrage und würde alle Läufe einer Liste hintereinander
schalten (bei Flows mit Wartezeit spürbar). Restrisiko: Zwei Läufe für dasselbe Element, die sich zeitlich
überlappen (zwei Abfragen innerhalb der Laufzeit), können doppelt senden. Bei Bedarf kann je Flow
`"parallelitaet": 1` unter `ausloeserAnpassungen` gesetzt werden (Folgen siehe oben).

**Ausnahme (konfigurierbar):** In `konfiguration/solution.json` unter `ausloeserAnpassungen` kann je Flow der
Schleifenschutz aufgehoben, die Einschränkung „nur bei Änderung“ entfernt, eigene Auslösebedingungen ergänzt,
die Parallelität begrenzt (`parallelitaet`) und ein Neuabruf des Elements zu Beginn eingeschaltet werden. Derzeit
nicht genutzt (der einzige Anwendungsfall, ÖBB-Task Mail_an_Anforderer, entfällt laut Kunde).

Startart: Maßgeblich ist die SharePoint-Zuordnung im Inventar des Exports. Bei Nintex mit bedingtem Start
gelten die Startoptionen aus dem Nintex-Workflow, weil Nintex die SharePoint-Autostarts dann ausschaltet.

## Aktionen

| Nintex / SPD 2010 | Power Automate |
|---|---|
| Workflowvariablen | eine Aktion *Variablen initialisieren* |
| Variable setzen | *Variable festlegen* (Typ beachtet: Zahl, Text, Sammlung) |
| Feld setzen / Element aktualisieren (aktuelles Element) | *Element aktualisieren*; aufeinanderfolgende Änderungen ohne Abhängigkeit werden zusammengefasst; Pflichtfelder der Liste werden mit ihrem aktuellen Wert mitgegeben |
| Ausführen wenn / Bedingung / Wenn-Sonst | *Bedingung* (bei Bedarf mit Sonst-Zweig). Nintex *Bedingung*: rechter Zweig = Ja, linker Zweig = Nein (belegt durch das kompilierte XOML) |
| Parallele Aktionen | parallele Zweige |
| Switch | *Auswahl* (Switch) |
| Zustandsautomat | linear als Folge von Bereichen; sonst Schleife *Bis* mit *Auswahl* |
| Pause für (Delay) | *Verzögerung*; danach wird das Element neu abgerufen (Änderungen während der Wartezeit bleiben erhalten) und die umschließende Bedingung erneut geprüft |
| E-Mail senden | Office 365 Outlook *E-Mail senden (V2)* |
| Liste abfragen | *Elemente abrufen* mit OData-Filter (aus CAML übersetzt), Seitenumbruch bis 5000 |
| Sammlungsoperation „Verbinden“ | *Auswählen* + `join()` |
| Für jeden (über Abfrageergebnis) | *Auf alle anwenden* direkt über die abgefragten Elemente |
| Workflow starten (NWF_setOeBBID) | Logik als Bereich eingebettet (derzeit nicht genutzt – NWF_setOeBBID entfällt laut Kunde) |
| Workflow beenden | *Beenden* (Erfolgreich) |
| Protokoll im Verlaufsliste | entfällt (Ausführungsverlauf von Power Automate ersetzt es) |

## Werte

| SharePoint-Feldtyp | Zugriff im Flow |
|---|---|
| Text, Notiz, Zahl | direkt |
| Auswahl, Nachschlagen | `?['Value']` |
| Person | Anzeige: `?['DisplayName']`, Mail-Empfänger: `?['Email']`; Nintex-Umwandlung „E-Mail-Adresse“ → `?['Email']`, „Anmeldename“ → `?['Claims']` |
| Personenvariable mit Umwandlung „Anzeigename“ | Variable = Mailadresse (für Empfänger), zusätzliche Variable `<Name>_Anzeigename` für Texte |
| Mehrfach-Person / -Nachschlagen / -Auswahl | Werte mit `, ` bzw. `;` verbunden (ohne Zusatzaktion) |
| Ja/Nein | in Texten „Ja“/„Nein“, in Bedingungen boolesch |
| Datum/Uhrzeit | Umrechnung von UTC nach W. Europe Standard Time, Format `dd.MM.yyyy` bzw. `dd.MM.yyyy HH:mm` |
| Kalender: Beginn/Ende ganztägiger Termine (`fAllDayEvent`) | ohne Zeitzonenumrechnung (SharePoint speichert sie ohne Zeitzone) |
| `_UIVersionString` | `{VersionNumber}` |
| `_CheckinComment` (Bibliothek) | eigene Abfrage *Eincheckkommentar abrufen* (REST `…/File?$select=CheckInComment`), der Dateiauslöser liefert ihn nicht |
| Felder mit führendem `_` | `OData__…` (Namenskonvention des SharePoint-Connectors) |
| Link zum Element (`{Common:ItemUrl}`) | `{Link}` |
| Ersteller/Bearbeiter des Starts (`InitiatorsDisplayName`) | Anzeigename des Bearbeiters |
| aktuelles Datum / aktuelle Uhrzeit | `utcNow()` umgerechnet |

**Listen mit mehr als 12 Nachschlage-/Personenspalten**: SharePoint Online bricht Abfragen ab 13
Verknüpfungen ab. Auslöser, *Element abrufen* und *Element aktualisieren* verwenden deshalb eine Ansicht
(Umgebungsvariable `bsbf_Ansicht_…`), die nur die benötigten Spalten enthält, siehe [Ansichten](Ansichten.md). In der aktuellen Auswahl ist keine solche Liste enthalten (ÖBB-Task entfällt).

Alte Links auf `https://connect.oebb.at/sites/BS-BF` in Mailtexten werden durch `bsbf_SiteCollectionUrl` ersetzt.

## Empfänger

| SharePoint 2016 | Power Automate |
|---|---|
| Benutzer (`buero\…`, `org\…`) | Adresse aus `bsbf_EmpfaengerZuordnung`; ab 6 Personen je Mailfeld über eine Aktion *Empfänger zuordnen* (Auswählen) direkt vor der Mail – hält die Ausdrücke unter der Grenze von 8.192 Zeichen |
| SharePoint-Gruppe | einmal je Lauf per *HTTP-Anforderung an SharePoint senden* aufgelöst (`sitegroups/getbyname`). Fehlt die Gruppe, läuft der Flow ohne diese Empfänger weiter. |
| feste Mailadresse | unverändert; Teile ohne `@` (z. B. `&nbsp;`) werden entfernt |
| Personenfeld / Variable | Mailadresse aus dem Feld bzw. der Variable. SharePoint-Gruppen in Personenfeldern liefern keine Adresse und entfallen (Hinweis auf der Flowseite) |
| Absender (From) | Postfach der Outlook-Verbindung |
| leere Empfängerliste | `bsbf_Ersatzempfaenger` |
| Testmodus | alle Mails nur an `bsbf_TestmodusEmpfaenger`, Cc/Bcc leer, Betreff `[TEST] …`, echte Empfänger oben im Text |

## Fehlerbehandlung

Alle fachlichen Aktionen liegen im Bereich `Versuch - Hauptablauf`. Schlägt etwas fehl, läuft `Fehler - Behandlung`:

1. *Fehlgeschlagene Aktionen in Bedingungen ermitteln* (alle Aktionen unterhalb der obersten Ebene einzeln über
   `actions()`, weil `result()` nur eine Ebene tief reicht), *Fehlgeschlagene Aktionen ermitteln* (`result()` des
   Hauptablaufs; Bedingungen, die nur wegen einer inneren Aktion gescheitert sind, entfallen dann) und
   *Fehlermeldungen zusammenstellen* (je Aktion `Name: Meldung | Antwort: …`, Antwort als Text gekürzt).
   Absichtlich geduldete Fehlschläge (fehlende SharePoint-Gruppe, Eincheckkommentar bei Ordnern) werden nicht
   gemeldet. Scheitert das Zusammenstellen, steht ein Hinweistext statt der Meldung – Protokoll und Mail laufen
   trotzdem.
2. *Fehler in Fehlerprotokoll schreiben*: neuer Eintrag in der Liste `bsbf_FehlerprotokollListe` der
   Stamm-Websitesammlung (`bsbf_SiteCollectionUrl`). Spalten: Flow (Titel), Zeitpunkt, Unterweb, Liste,
   Fehlermeldung, Ausführung (Link zum Lauf), Element (Adresse als Text – Hyperlink-Spalten fassen nur 255
   Zeichen), Flow-ID, Lauf-ID, Umgebung; Bearbeitungsstatus
   startet mit *Offen*. Anlegen der Liste: `skripte/New-BSBFFehlerprotokollListe.ps1`.
3. Direkte Fehlermail an `bsbf_FehlerEmpfaenger` **nur, wenn Schritt 2 gescheitert ist** (Notfallweg). Im
   Normalfall verständigt der Flow *Fehlerbenachrichtigung* die Empfänger (siehe unten).
4. Lauf als fehlgeschlagen beenden; er bleibt damit in der Ausführungsübersicht sichtbar.

Ein Element, das vor dem Lauf oder während einer Wartezeit gelöscht wurde, gilt nicht als Fehler (kein Eintrag,
keine Mail).

### Flow „Fehlerbenachrichtigung“ (zusätzlich, kein Gegenstück in SharePoint 2016)

`BS-BF | (Stammweb) | Flow-Fehlerprotokoll | Fehlerbenachrichtigung` ist ein **Sammelflow nach Zeitplan**
(Standard alle 15 Minuten, `fehlerbenachrichtigungIntervallMinuten` in `konfiguration/solution.json`; der Wert muss
60 teilen, z. B. 5, 10, 15, 30, 60 – die Läufe liegen dann fest auf :00, :15, …):

1. höchstens 100 Einträge mit *Benachrichtigt = Nein* aus `bsbf_FehlerprotokollListe` der Stamm-Websitesammlung
   abrufen (Spalte indiziert),
2. nur wenn Einträge da sind und `bsbf_FehlerEmpfaenger` gesetzt ist: **eine** Mail an `bsbf_FehlerEmpfaenger`
   (mehrere Adressen mit `;` trennen; Pflege: Lösung → Umgebungsvariable → *Aktueller Wert*) mit einer Tabelle der
   Einträge des Dienstkontos (`bsbf_DienstkontoEMail`, verglichen mit Mailadresse und Anmeldename des Erstellers).
   Stammen alle neuen Einträge von anderen Konten, nennt die Mail nur deren Anzahl (Betreff „… unbekannte Einträge …“).
   Inhalt je Zeile: Zeitpunkt, Flow, Unterweb/Liste, Fehlermeldung, Links zur Ausführung, zum Element und zum
   Protokolleintrag. Einträge anderer Konten werden nur gezählt (Hinweis in der Mail), nie still verworfen.
3. erst danach alle abgerufenen Einträge auf *Benachrichtigt = Ja* setzen – scheitert der Versand, folgen sie im
   nächsten Lauf.

Warum kein Auslöser je Eintrag: keine Mailflut bei Massenfehlern, und ein Flow, der regelmäßig läuft, wird nicht
wegen fehlender Auslöseraktivität (90 Tage) abgeschaltet. Höchstens ein Lauf gleichzeitig (Parallelität 1), damit
überlappende Läufe nichts doppelt senden. Sicherheit: Inhalte nur von Einträgen des Dienstkontos, alle Werte
HTML-maskiert, Links nur zu `https://make.powerautomate.com/` bzw. zum SharePoint-Host der Stamm-Websitesammlung.
Last: ein Abruf je Intervall (96 am Tag bei 15 Minuten).

Eigene Fehler (Liste nicht erreichbar, Spalte fehlt, Rechte, Markieren gescheitert): Bereich *Fehler - Behandlung*
sendet eine kurze Mail direkt an `bsbf_FehlerEmpfaenger` – nur im ersten geplanten Lauf jeder Stunde (Planzeit des
Auslösers), damit ein Dauerfehler
keine Mailflut auslöst – und beendet den Lauf als fehlgeschlagen. Ins Protokoll schreibt der Flow bewusst nicht
(sonst Endlosschleife). Scheitert er 14 Tage lang, schaltet Power Automate ihn ab – deshalb einen Mitbesitzer mit
gelesenem Postfach eintragen (erhält Warnmails). Abschaltbar mit `"fehlerbenachrichtigung": false` in `konfiguration/solution.json`.
