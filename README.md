# BS-BF – Workflows von SharePoint 2016 nach Power Automate

Dieses Repository enthält eine **Power-Platform-Solution** mit allen 47 Workflows der Websitesammlung
`https://connect.oebb.at/sites/BS-BF` (37 Nintex Workflow 2016, 10 SharePoint Designer 2010),
umgesetzt als Power-Automate-Cloud-Flows für SharePoint Online. Dazu gehören die Werkzeuge, mit denen
die Solution aus dem Workflow-Export erzeugt wird, und die Skripte für die Bereitstellung.

**Importierbare Solution:** [`solution/BSBFWorkflows_1_0_0_1.zip`](solution/) (nicht verwaltet)

## Inhalt

| Ordner | Inhalt |
|---|---|
| `solution/` | Importierbare Solution (ZIP) und der entpackte Inhalt (zum Nachvollziehen in Git) |
| `deployment/` | Vorlage der Bereitstellungsdatei, Liste aller Umgebungsvariablen |
| `skripte/` | PowerShell: Bereitstellungsdatei erzeugen, Empfängerzuordnung befüllen, Import |
| `konfiguration/` | `solution.json` (Herausgeber, Präfix, Version, Zeitplan …), erzeugte Hilfsdateien |
| `dokumentation/` | [Flow-Übersicht](dokumentation/Flow-Uebersicht.md), eine Seite je Flow, [Umsetzungsregeln](dokumentation/Umsetzungsregeln.md) |
| `werkzeuge/` | Python-Werkzeuge: Parser, Generator, Solution-Paket, Prüfung |
| `quelle/` | Original-Export (`WFExport.zip`) und das Export-Skript |

## Aufbau der Solution

### Flownamen
Jeder Flow ist eindeutig seinem Unterweb und seiner Liste zugeordnet:

```
BS-BF | <Unterweb> | <Liste> | <ursprünglicher Workflowname>
BS-BF | BT/TS | ÖBB-Task | NWF_OEBBTasks_MailVersand
BS-BF | Entstoermanagement/REM | Bereitschaft Mitte | Bereitschaftsdatenpfelge Mitte
BS-BF | BT/TS | Website-Workflow | Website-WF_Team-Aufgaben_Fälligkeit
```

Die Flowbeschreibung nennt Quelle (Nintex/SharePoint Designer), Liste, Web und Startart.

### Aktionsnamen
Sprechende deutsche Namen nach dem Muster *Tätigkeit – Gegenstand*, z. B.
`Bedingung - MailREMOst ist Ja`, `E-Mail senden - an g940572`, `Element aktualisieren - Aenderungsmail`,
`Auswahl - varTaskStatusOeBB`, `Verzögerung - 15 Minuten`. Bedingungen und Mail-Aktionen tragen in der
Notiz die ursprüngliche Bedingung bzw. die ursprünglichen Empfänger.

### Verbindungsverweise
| Logischer Name | Connector |
|---|---|
| `bsbf_SharePointOnline` | SharePoint |
| `bsbf_Office365Outlook` | Office 365 Outlook |

Empfehlung: beide Verbindungen mit einem **Dienstkonto** anlegen (Lizenz mit Postfach). Mails werden dann
von diesem Postfach versendet.

### Umgebungsvariablen
| Schemaname | Typ | Zweck |
|---|---|---|
| `bsbf_SiteCollectionUrl` | Text | URL der Websitesammlung in SharePoint Online. Ersetzt alte Links in Mailtexten. |
| `bsbf_Web_<Unterweb>` (12×) | Text | URL je Unterweb (`dataset` der SharePoint-Aktionen) |
| `bsbf_Liste_<Web>_<Liste>` (32×) | Text | Listentitel oder GUID; Standard = Titel aus SharePoint 2016 (inkl. der nicht exportierten Liste `SSP-VLC-User`) |
| `bsbf_Ansicht_BT_TS_OeBB_Task` | Text | **Pflicht.** GUID einer Ansicht der Liste ÖBB-Task (mehr als 12 Nachschlage-/Personenspalten), siehe [Ansichten](dokumentation/Ansichten.md) |
| `bsbf_EmpfaengerZuordnung` | JSON | Windows-Konto aus SharePoint 2016 → E-Mail-Adresse (79 Konten) |
| `bsbf_DienstkontoEMail` | Text | Konto der SharePoint-Verbindung; dessen Änderungen lösen keine Flows aus (Schleifenschutz) |
| `bsbf_FehlerEmpfaenger` | Text | Empfänger der Fehlermails |
| `bsbf_Ersatzempfaenger` | Text | Erhält Mails, deren Empfängerliste sonst leer wäre |
| `bsbf_TestmodusEmpfaenger` | Text | Wenn gesetzt: **alle** Mails gehen nur an diese Adresse, Betreff mit `[TEST]` |

Insgesamt 51 Umgebungsvariablen. Die vollständige Liste steht in [`deployment/umgebungsvariablen.json`](deployment/umgebungsvariablen.json).

## Umsetzung nach Microsoft-Empfehlungen

* **Solution-fähig:** Flows, Verbindungsverweise und Umgebungsvariablen in einer Solution; keine fest
  eingetragenen URLs, Listen oder Adressen.
* **Auslösebedingungen statt Bedingungen im Flow:** Der Flow startet nur, wenn er wirklich etwas zu tun hat
  (Nintex-Startbedingungen, „nur bei Änderung“, Schleifenschutz). Das spart Ausführungen und API-Aufrufe.
* **Fehlerbehandlung (Try/Catch):** Bereich `Versuch - Hauptablauf`, danach `Fehler - Behandlung` mit Fehlermail
  samt Link zur Ausführung, und der Lauf wird als fehlgeschlagen markiert.
* **Ressourcenschonend:** alle Variablen in einer Aktion, aufeinanderfolgende Feldänderungen in einem
  Aktualisierungsaufruf, SharePoint-Gruppen einmal je Lauf aufgelöst, Werte aus Listen ohne Zusatzaktionen gelesen.
* **Ausgeschaltet importiert:** Flows laufen erst, wenn Verbindungen und Variablen gesetzt sind.
* **Testmodus:** gefahrloser Test mit echten Daten, ohne dass Mails an Fachanwender gehen.

Was bei der Umsetzung bewusst anders ist als in SharePoint 2016, steht in
[Umsetzungsregeln](dokumentation/Umsetzungsregeln.md). Hinweise zu einzelnen Flows stehen jeweils auf der
Flowseite unter `dokumentation/flows/`.

## Bereitstellung

1. **Empfängerzuordnung erzeugen** (Windows-Konten → Mailadressen), auf einem Rechner in der Domäne:
   ```powershell
   .\skripte\Fill-EmpfaengerZuordnung.ps1 -Quelle AD
   ```
   oder über Microsoft Graph mit dem eigenen Konto (delegiert, `User.Read.All`):
   ```powershell
   .\skripte\Fill-EmpfaengerZuordnung.ps1 -Quelle Graph
   ```
2. **Ansicht für ÖBB-Task anlegen** (SharePoint Online, Unterweb BT/TS): eine Ansicht mit genau den Spalten aus
   [Ansichten](dokumentation/Ansichten.md) anlegen und ihre GUID (`View={…}` in der URL) notieren.
   Sie kommt in `bsbf_Ansicht_BT_TS_OeBB_Task`.
3. **Bereitstellungsdatei erzeugen**, zuerst mit Testmodus:
   ```powershell
   .\skripte\New-DeploymentSettings.ps1 -BasisUrl "https://<tenant>.sharepoint.com/sites/BS-BF" `
       -DienstkontoEMail "<dienstkonto>@oebb.at" -FehlerEmpfaenger "<admin>@oebb.at" `
       -Ersatzempfaenger "<team>@oebb.at" -TestmodusEmpfaenger "<ich>@oebb.at"
   ```
   Weichen Listen in SharePoint Online ab: `-ListenAbweichungen @{ 'bsbf_Liste_BT_TS_OeBB_Task' = '<Titel oder GUID>' }`.
   Die Ansicht-GUID mitgeben: `-Ansichten @{ 'bsbf_Ansicht_BT_TS_OeBB_Task' = '<GUID>' }`.
4. **Importieren** (Power Platform CLI, Anmeldung mit dem eigenen Konto):
   ```powershell
   .\skripte\Import-BSBFSolution.ps1 -UmgebungsUrl "https://<umgebung>.crm4.dynamics.com"
   ```
   Alternativ in make.powerapps.com: *Lösungen → Importieren → `solution/BSBFWorkflows_1_0_0_1.zip`*;
   dabei Verbindungen auswählen und Umgebungsvariablen eintragen.
5. In der Solution die **Verbindungsverweise** prüfen und die Flows **einschalten**.
6. Mit Testmodus prüfen. Danach `bsbf_TestmodusEmpfaenger` leeren (Umgebungsvariable → *Aktueller Wert*).

## Bekannte Einschränkungen

* **SharePoint-Gruppen in Personenfeldern** (z. B. „Zugewiesen an“ im Website-Workflow Team-Aufgaben):
  Der SharePoint-Connector liefert für Gruppen keine Mailadresse, diese Empfänger entfallen. Abhilfe:
  E-Mail-aktivierte Gruppe/Verteiler eintragen oder Personen statt Gruppen auswählen.
* **Website-Workflow „Team-Aufgaben Fälligkeit“:** Der ursprüngliche Zeitplan ist nicht im Export enthalten;
  der Flow läuft Mo–Fr um 07:00 (`konfiguration/solution.json`).
* **Verlaufsprotokoll und Absender:** Einträge ins Workflow-Verlaufsprotokoll entfallen (Ausführungsverlauf in
  Power Automate), Mails gehen vom Postfach der Outlook-Verbindung.
* **Doppelte Mails** sind durch den Neuabruf zu Beginn weitgehend ausgeschlossen; überlappen sich zwei Läufe für
  dasselbe Element zeitlich, bleibt ein kleines Restrisiko (Details in den Umsetzungsregeln).
* **Zusätzlicher manueller Start** neben dem automatischen Start wird nicht abgebildet.
* **Listen müssen mit denselben internen Spaltennamen** in SharePoint Online vorhanden sein (1:1-Migration).
* Hinweise, die nur einzelne Flows betreffen, stehen auf der jeweiligen Flowseite unter `dokumentation/flows/`.

## Neu erzeugen

Die Solution wird vollständig aus dem Export erzeugt. Nach Änderungen an Werkzeugen oder Konfiguration:

```bash
python werkzeuge/build.py
```

```bash
python werkzeuge/pruefen.py
```

`build.py` schreibt Solution, Dokumentation und Hilfsdateien neu. `pruefen.py` prüft alle Flows statisch
(Ausdruckssyntax, Verweise auf Aktionen, Variablen und Parameter, runAfter, Grenzwerte, Paketaufbau).
Version und Herausgeber stehen in `konfiguration/solution.json`. Für ein Update die Version erhöhen.
