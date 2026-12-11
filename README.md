# BS-BF – Workflows von SharePoint 2016 nach Power Automate

Dieses Repository enthält eine **Power-Platform-Solution** mit den vom Kunden benötigten Workflows der
Websitesammlung `https://connect.oebb.at/sites/BS-BF`, umgesetzt als Power-Automate-Cloud-Flows für SharePoint
Online. Exportiert wurden 47 Workflows (37 Nintex Workflow 2016, 10 SharePoint Designer 2010); laut
Kundenfeedback vom 11.12.2026 werden **29** benötigt (22 grün, 7 orange), 18 entfallen. Dazu kommt der neue Flow
**Fehlerbenachrichtigung** (30 Flows in der Solution). Dazu gehören die Werkzeuge, mit denen
die Solution aus dem Workflow-Export erzeugt wird, und die Skripte für die Bereitstellung.

**Importierbare Solution:** [`solution/BSBFWorkflows_1_0_0_2.zip`](solution/) (nicht verwaltet, Version 1.0.0.2)

## Kundenauswahl

Welche Flows gebaut werden, steht in `konfiguration/solution.json` unter `kundenauswahl` (Status je Flow:
`grün`, `orange` = benötigt, `entfällt` = nicht in der Solution). Die Liste der entfallenen Flows steht am Ende der
[Flow-Übersicht](dokumentation/Flow-Uebersicht.md). Umgebungsvariablen, die nur entfallene Flows brauchten
(Webs APPL, Entstoermanagement, FAQ, VCC, Listen, die Ansicht für ÖBB-Task), sind nicht mehr enthalten.
Ändert sich die Auswahl: Status anpassen, `python werkzeuge/build.py` ausführen. Jeder exportierte Workflow braucht
einen Status und jeder Status einen passenden Workflow, sonst bricht der Bau ab (Schutz vor Tippfehlern).

**Wichtig bei einer bereits importierten Vorgängerversion (1.0.0.1):** Ein Update einer nicht verwalteten
Solution entfernt keine Komponenten. Die entfallenen Flows und Umgebungsvariablen in der Umgebung bitte von
Hand löschen (Lösung öffnen → Komponente → *Löschen*), oder in einer frischen Umgebung importieren.

## Inhalt

| Ordner | Inhalt |
|---|---|
| `solution/` | Importierbare Solution (ZIP) und der entpackte Inhalt (zum Nachvollziehen in Git) |
| `deployment/` | Vorlage der Bereitstellungsdatei, Liste aller Umgebungsvariablen |
| `skripte/` | PowerShell: Fehlerprotokoll-Liste anlegen, Bereitstellungsdatei erzeugen, Empfängerzuordnung befüllen, Import |
| `konfiguration/` | `solution.json` (Herausgeber, Präfix, Version, Zeitplan …), erzeugte Hilfsdateien |
| `dokumentation/` | [Flow-Übersicht](dokumentation/Flow-Uebersicht.md), eine Seite je Flow, [Umsetzungsregeln](dokumentation/Umsetzungsregeln.md) |
| `werkzeuge/` | Python-Werkzeuge: Parser, Generator, Solution-Paket, Prüfung |
| `quelle/` | Original-Export (`WFExport.zip`) und das Export-Skript |

## Aufbau der Solution

### Flownamen
Jeder Flow ist eindeutig seinem Unterweb und seiner Liste zugeordnet:

```
BS-BF | <Unterweb> | <Liste> | <ursprünglicher Workflowname>
BS-BF | BT/TS | Störungshilfe | WF_Stoerungshilfe_Mail_erstellt
BS-BF | GSMR/TS | Info Allgemein | WF-Nintex_InfoAllgemein_Mail_neu
BS-BF | ZEM | KalenderZEM | FelderFuellen-KalenderZEM
```

Die Flowbeschreibung nennt Quelle (Nintex/SharePoint Designer), Liste, Web und Startart.

### Aktionsnamen
Sprechende deutsche Namen nach dem Muster *Tätigkeit – Gegenstand*, z. B.
`Bedingung - Mail-BT ist Ja`, `E-Mail senden - an g940572`, `Element aktualisieren - Änderungs-Mail`,
`Verzögerung - 1 Minuten`. Bedingungen und Mail-Aktionen tragen in der
Notiz die ursprüngliche Bedingung bzw. die ursprünglichen Empfänger. Notizen sind auf 256 Zeichen begrenzt (Microsoft-Grenze);
längere stehen vollständig auf der Flowseite unter `dokumentation/flows/`.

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
| `bsbf_Web_<Unterweb>` (7×) | Text | URL je Unterweb (`dataset` der SharePoint-Aktionen) |
| `bsbf_Liste_<Web>_<Liste>` (19×) | Text | Listentitel oder GUID; Standard = Titel aus SharePoint 2016 (inkl. der nicht exportierten Liste `SSP-VLC-User`) |
| `bsbf_FehlerprotokollListe` | Text | Liste in der Stamm-Websitesammlung, in die jeder Flow seine Fehler schreibt (Standard `Flow-Fehlerprotokoll`) |
| `bsbf_EmpfaengerZuordnung` | JSON | Windows-Konto aus SharePoint 2016 → E-Mail-Adresse (74 Konten) |
| `bsbf_DienstkontoEMail` | Text | Konto der SharePoint-Verbindung; dessen Änderungen lösen keine Flows aus (Schleifenschutz) |
| `bsbf_FehlerEmpfaenger` | Text | **Empfänger der Fehlerbenachrichtigung** (mehrere mit `;` trennen; leer = nur Eintrag im Fehlerprotokoll) |
| `bsbf_Ersatzempfaenger` | Text | Erhält Mails, deren Empfängerliste sonst leer wäre |
| `bsbf_TestmodusEmpfaenger` | Text | Wenn gesetzt: **alle** Mails gehen nur an diese Adresse, Betreff mit `[TEST]` |

Insgesamt 33 Umgebungsvariablen (nur solche, die ein enthaltener Flow verwendet). Die vollständige Liste steht in [`deployment/umgebungsvariablen.json`](deployment/umgebungsvariablen.json).

## Umsetzung nach Microsoft-Empfehlungen

* **Solution-fähig:** Flows, Verbindungsverweise und Umgebungsvariablen in einer Solution; keine fest
  eingetragenen URLs, Listen oder Adressen.
* **Auslösebedingungen statt Bedingungen im Flow:** Der Flow startet nur, wenn er wirklich etwas zu tun hat
  (Nintex-Startbedingungen, „nur bei Änderung“, Schleifenschutz). Das spart Ausführungen und API-Aufrufe.
* **Fehlerbehandlung (Try/Catch):** Bereich `Versuch - Hauptablauf`, danach `Fehler - Behandlung`: Eintrag in der
  Liste **Flow-Fehlerprotokoll** der Stamm-Websitesammlung (Flow, Unterweb, Liste, Fehlermeldung, Link zur
  Ausführung, Element), danach wird der Lauf als fehlgeschlagen markiert.
* **Zentrale Fehlerbenachrichtigung:** Der Flow `BS-BF | (Stammweb) | Flow-Fehlerprotokoll | Fehlerbenachrichtigung`
  läuft alle 15 Minuten und schickt **eine Sammelmail** mit allen neuen Einträgen an `bsbf_FehlerEmpfaenger`
  (keine Mailflut bei Massenfehlern; erst nach erfolgreichem Versand gelten Einträge als gemeldet). Angezeigt werden
  nur Einträge des Dienstkontos, alle Werte werden HTML-maskiert. Eigene Fehler meldet er direkt (höchstens etwa
  stündlich). Scheitert das Schreiben ins Protokoll, sendet der
  betroffene Flow die Fehlermail selbst (Notfallweg).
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
2. **Fehlerprotokoll-Liste anlegen** (Stamm-Websitesammlung in SharePoint Online, PnP.PowerShell, delegiert,
   **in PowerShell 7 / pwsh** – PnP.PowerShell läuft nicht unter Windows PowerShell 5.1):
   ```powershell
   .\skripte\New-BSBFFehlerprotokollListe.ps1 -SiteUrl "https://<tenant>.sharepoint.com/sites/BS-BF" `
       -ClientId "<Client-ID der PnP-App-Registrierung>" -Dienstkonto "<dienstkonto>@oebb.at" `
       -Bearbeiter "<admin1>@oebb.at", "<admin2>@oebb.at"
   ```
   Legt die Liste `Flow-Fehlerprotokoll` mit allen Spalten und den Ansichten *Alle Elemente* und *Offene Fehler* an.
   Dienstkonto und Bearbeiter erhalten Mitwirken, alle anderen mit Schreibrecht werden auf Lesen gesetzt (nur die
   Flows sollen Einträge anlegen; `-SchreibrechteBelassen` schaltet das ab). Mehrfach ausführbar.
3. **Bereitstellungsdatei erzeugen**, zuerst mit Testmodus:
   ```powershell
   .\skripte\New-DeploymentSettings.ps1 -BasisUrl "https://<tenant>.sharepoint.com/sites/BS-BF" `
       -DienstkontoEMail "<dienstkonto>@oebb.at" -FehlerEmpfaenger "<admin>@oebb.at" `
       -Ersatzempfaenger "<team>@oebb.at" -TestmodusEmpfaenger "<ich>@oebb.at"
   ```
   Weichen Listen in SharePoint Online ab: `-ListenAbweichungen @{ 'bsbf_Liste_BT_TS_CC_Info' = '<Titel oder GUID>' }`.
4. **Importieren** (Power Platform CLI, Anmeldung mit dem eigenen Konto):
   ```powershell
   .\skripte\Import-BSBFSolution.ps1 -UmgebungsUrl "https://<umgebung>.crm4.dynamics.com"
   ```
   Alternativ in make.powerapps.com: *Lösungen → Importieren → `solution/BSBFWorkflows_1_0_0_2.zip`*;
   dabei Verbindungen auswählen und Umgebungsvariablen eintragen.
5. In der Solution die **Verbindungsverweise** prüfen und die Flows **einschalten**.
6. Mit Testmodus prüfen. Danach `bsbf_TestmodusEmpfaenger` leeren (Umgebungsvariable → *Aktueller Wert*).

## Bekannte Einschränkungen

* **SharePoint-Gruppen in Personenfeldern:** Der SharePoint-Connector liefert für Gruppen keine Mailadresse,
  diese Empfänger entfallen (Hinweis auf der Flowseite, falls betroffen).
* **Fehlermeldung im Fehlerprotokoll:** `result()` reicht laut Microsoft nur eine Ebene tief. Die Flows werten
  deshalb zusätzlich alle Aktionen in Bedingungen einzeln aus (`actions()`), sodass auch Mailfehler in Bedingungen
  mit ihrer eigentlichen Meldung erscheinen. Nur Aktionen innerhalb von Schleifen (derzeit in keinem Flow) lassen
  sich von außen nicht auswerten; dort steht die Schleife – Details über den Link zur Ausführung.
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
