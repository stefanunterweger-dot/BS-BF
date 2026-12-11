#Requires -Version 7.2
<#
.SYNOPSIS
    Legt die Liste "Flow-Fehlerprotokoll" in der Stamm-Websitesammlung an. In diese Liste schreiben alle
    BS-BF-Flows bei einem Fehler einen Eintrag (Flow, Fehlermeldung, Link zur Ausführung, Element).

.DESCRIPTION
    - In PowerShell 7 (pwsh) ausführen: PnP.PowerShell 2.x braucht PowerShell 7.2, 3.x braucht 7.4.
      Windows PowerShell 5.1 wird nicht unterstützt.
    - Benötigt das Modul PnP.PowerShell (Install-Module PnP.PowerShell -Scope CurrentUser) und eine eigene
      Entra-ID-App-Registrierung für PnP (delegierte Berechtigung, Parameter -ClientId).
    - Anmeldung interaktiv mit dem eigenen Konto (delegiert). Das Konto braucht Vollzugriff auf die Website.
    - Das Skript kann mehrfach ausgeführt werden: Vorhandene Liste und Spalten bleiben erhalten, Fehlendes wird ergänzt.
    - Mit -Dienstkonto erhält das Konto der SharePoint-Verbindung der Flows Mitwirken-Rechte auf der Liste
      (die Liste erhält dafür eigene Berechtigungen, die bestehenden werden kopiert).

    Spalten (interne Namen, müssen so heißen – die Flows schreiben genau diese):
      Title (Anzeige "Flow"), Zeitpunkt, Unterweb, Liste, Fehlermeldung, Ausfuehrung, ElementLink, FlowId, LaufId,
      Umgebung, Bearbeitungsstatus, Bemerkung

    Nach dem Anlegen: Titel (oder GUID) der Liste in die Umgebungsvariable bsbf_FehlerprotokollListe eintragen
    (Standard "Flow-Fehlerprotokoll" passt, wenn der Titel nicht geändert wird).

.EXAMPLE
    .\New-BSBFFehlerprotokollListe.ps1 -SiteUrl "https://contoso.sharepoint.com/sites/BS-BF" `
        -ClientId "00000000-0000-0000-0000-000000000000" -Dienstkonto "svc-flow@contoso.com"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^https://')]
    [string] $SiteUrl,

    # Client-ID der Entra-ID-App-Registrierung für PnP.PowerShell (Register-PnPEntraIDAppForInteractiveLogin)
    [Parameter(Mandatory = $true)]
    [string] $ClientId,

    [string] $ListenTitel = 'Flow-Fehlerprotokoll',

    # Optional: Konto der SharePoint-Verbindung der Flows (UPN), erhält Mitwirken auf der Liste
    [string] $Dienstkonto = ''
)

$ErrorActionPreference = 'Stop'
if (-not (Get-Module -ListAvailable -Name PnP.PowerShell)) {
    throw 'Modul PnP.PowerShell fehlt. Installation: Install-Module PnP.PowerShell -Scope CurrentUser'
}
Import-Module PnP.PowerShell

Connect-PnPOnline -Url $SiteUrl.TrimEnd('/') -ClientId $ClientId -Interactive

# ------------------------------------------------------------------ Liste
$listenUrl = 'Lists/FlowFehlerprotokoll'
$liste = Get-PnPList -Identity $ListenTitel -ErrorAction SilentlyContinue
if (-not $liste) {
    # auch finden, wenn die Liste umbenannt oder das Skript mit anderem -ListenTitel gestartet wurde
    $liste = Get-PnPList -Identity $listenUrl -ErrorAction SilentlyContinue
    if ($liste) { Write-Warning "Liste unter $listenUrl hat den Titel '$($liste.Title)' – dieser Titel gehört in bsbf_FehlerprotokollListe." }
}
if (-not $liste) {
    Write-Host "Lege Liste '$ListenTitel' an …"
    $liste = New-PnPList -Title $ListenTitel -Template GenericList -Url $listenUrl -OnQuickLaunch:$false
    Set-PnPList -Identity $liste -Description 'Fehler der Power-Automate-Flows BS-BF (automatisch befüllt). Bitte nicht umbenennen.' `
        -EnableVersioning $false -EnableAttachments $false | Out-Null
} else {
    Write-Host "Liste '$($liste.Title)' ist bereits vorhanden – fehlende Spalten werden ergänzt."
}

# Titel-Spalte als "Flow" anzeigen
Set-PnPField -List $liste -Identity 'Title' -Values @{ Title = 'Flow' } | Out-Null

# ------------------------------------------------------------------ Spalten
$spalten = @(
    '<Field Type="DateTime" Name="Zeitpunkt" StaticName="Zeitpunkt" DisplayName="Zeitpunkt" Format="DateTime" Indexed="TRUE" />'
    '<Field Type="Text" Name="Unterweb" StaticName="Unterweb" DisplayName="Unterweb" MaxLength="255" />'
    '<Field Type="Text" Name="Liste" StaticName="Liste" DisplayName="Liste" MaxLength="255" />'
    '<Field Type="Note" Name="Fehlermeldung" StaticName="Fehlermeldung" DisplayName="Fehlermeldung" RichText="FALSE" NumLines="8" />'
    '<Field Type="URL" Name="Ausfuehrung" StaticName="Ausfuehrung" DisplayName="Ausführung" Format="Hyperlink" />'
    # Element-Adresse als Text: Hyperlink-Spalten fassen nur 255 Zeichen, Dateiadressen sind oft länger
    '<Field Type="Note" Name="ElementLink" StaticName="ElementLink" DisplayName="Element" RichText="FALSE" NumLines="2" />'
    '<Field Type="Text" Name="FlowId" StaticName="FlowId" DisplayName="Flow-ID" MaxLength="255" />'
    '<Field Type="Text" Name="LaufId" StaticName="LaufId" DisplayName="Lauf-ID" MaxLength="255" />'
    '<Field Type="Text" Name="Umgebung" StaticName="Umgebung" DisplayName="Umgebung" MaxLength="255" />'
    '<Field Type="Choice" Name="Bearbeitungsstatus" StaticName="Bearbeitungsstatus" DisplayName="Bearbeitungsstatus" Format="Dropdown" Indexed="TRUE"><Default>Offen</Default><CHOICES><CHOICE>Offen</CHOICE><CHOICE>In Bearbeitung</CHOICE><CHOICE>Erledigt</CHOICE></CHOICES></Field>'
    '<Field Type="Note" Name="Bemerkung" StaticName="Bemerkung" DisplayName="Bemerkung" RichText="FALSE" NumLines="4" />'
)
$vorhanden = @{}
Get-PnPField -List $liste | ForEach-Object { $vorhanden[$_.InternalName] = $_.TypeAsString }
foreach ($xml in $spalten) {
    $feld = ([xml]$xml).Field
    $name = $feld.Name
    if ($vorhanden.ContainsKey($name)) {
        if ($vorhanden[$name] -ne $feld.Type) {
            Write-Warning ("Spalte $name hat den Typ $($vorhanden[$name]), erwartet $($feld.Type). " +
                "Bei leerer Liste: Spalte löschen und Skript erneut ausführen.")
        } else {
            Write-Host "  Spalte $name vorhanden"
        }
        continue
    }
    $mitId = $xml -replace '^<Field ', ('<Field ID="{' + [guid]::NewGuid() + '}" ')
    Add-PnPFieldFromXml -List $liste -FieldXml $mitId | Out-Null
    Write-Host "  Spalte $name angelegt" -ForegroundColor Green
}

# ------------------------------------------------------------------ Ansichten
$felder = @('Zeitpunkt', 'LinkTitle', 'Unterweb', 'Liste', 'Fehlermeldung', 'Ausfuehrung', 'ElementLink', 'Bearbeitungsstatus')
$sortierung = '<OrderBy><FieldRef Name="Zeitpunkt" Ascending="FALSE" /></OrderBy>'
$standard = Get-PnPView -List $liste | Where-Object { $_.DefaultView } | Select-Object -First 1
Set-PnPView -List $liste -Identity $standard.Id -Fields $felder -Values @{ ViewQuery = $sortierung; RowLimit = [uint32]100 } | Out-Null
if (-not (Get-PnPView -List $liste -Identity 'Offene Fehler' -ErrorAction SilentlyContinue)) {
    Add-PnPView -List $liste -Title 'Offene Fehler' -Fields $felder -RowLimit 100 `
        -Query ('<Where><Neq><FieldRef Name="Bearbeitungsstatus" /><Value Type="Choice">Erledigt</Value></Neq></Where>' + $sortierung) | Out-Null
    Write-Host "Ansicht 'Offene Fehler' angelegt" -ForegroundColor Green
}

# ------------------------------------------------------------------ Berechtigung Dienstkonto
if ($Dienstkonto) {
    $liste = Get-PnPList -Identity $liste.Id -Includes HasUniqueRoleAssignments
    if (-not $liste.HasUniqueRoleAssignments) {
        Set-PnPList -Identity $liste -BreakRoleInheritance -CopyRoleAssignments | Out-Null
    }
    # Rollenname sprachunabhängig über den Rollentyp ermitteln
    $rolle = Get-PnPRoleDefinition | Where-Object { $_.RoleTypeKind -eq 'Contributor' } | Select-Object -First 1
    Set-PnPListPermission -Identity $liste -User $Dienstkonto -AddRole $rolle.Name | Out-Null
    Write-Host "Dienstkonto $Dienstkonto hat '$($rolle.Name)' auf der Liste." -ForegroundColor Green
}

$liste = Get-PnPList -Identity $liste.Id
Write-Host ''
Write-Host "Fertig. Liste: $($liste.Title)  GUID: $($liste.Id)" -ForegroundColor Green
Write-Host "Umgebungsvariable bsbf_FehlerprotokollListe = '$($liste.Title)' (oder die GUID)."
