<#
.SYNOPSIS
    Erzeugt die Bereitstellungsdatei (deploymentSettings.json) für den Import der BS-BF-Solution mit
    "pac solution import --settings-file".

.DESCRIPTION
    Setzt alle Umgebungsvariablen der Solution:
      - Web-URLs aller Unterwebs aus EINER Basis-URL (die Unterwebs sind in SharePoint Online 1:1 gleich aufgebaut)
      - Listen (Standard: Titel wie in SharePoint 2016)
      - Ansichten für Listen mit mehr als 12 Nachschlagespalten (derzeit keine Liste betroffen, siehe dokumentation/Ansichten.md)
      - Dienstkonto, Fehler-, Ersatz- und Testmodus-Empfänger
      - Empfängerzuordnung (JSON-Datei aus Fill-EmpfaengerZuordnung.ps1)
      - Verbindungs-IDs für die Verbindungsverweise (optional; ohne ID fragt der Import nicht nach,
        die Verbindungen werden dann in der Solution zugeordnet)

.EXAMPLE
    .\New-DeploymentSettings.ps1 -BasisUrl "https://contoso.sharepoint.com/sites/BS-BF" `
        -DienstkontoEMail "svc-flow@contoso.com" -FehlerEmpfaenger "admin@contoso.com" `
        -TestmodusEmpfaenger "ich@contoso.com" `
        -ListenAbweichungen @{ 'bsbf_Liste_BT_TS_CC_Info' = 'CC-Info' }
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^https://')]
    [string] $BasisUrl,

    [Parameter(Mandatory = $true)]
    [string] $DienstkontoEMail,

    [string] $FehlerEmpfaenger = '',
    [string] $Ersatzempfaenger = '',
    [string] $TestmodusEmpfaenger = '',

    # JSON-Datei aus Fill-EmpfaengerZuordnung.ps1
    [string] $EmpfaengerZuordnungDatei = (Join-Path $PSScriptRoot '..\deployment\empfaengerzuordnung.json'),

    # Abweichende Listen: Hashtable Schemaname -> Titel oder GUID, z. B. @{ 'bsbf_Liste_BT_TS_CC_Info' = 'CC-Info' }
    [hashtable] $ListenAbweichungen = @{},

    # Ansicht-GUIDs: Hashtable Schemaname -> GUID, z. B. @{ 'bsbf_Ansicht_<Unterweb>_<Liste>' = '<GUID>' } (derzeit nicht benötigt)
    [hashtable] $Ansichten = @{},

    [string] $SharePointConnectionId = '',
    [string] $OutlookConnectionId = '',

    [string] $Ausgabe = (Join-Path $PSScriptRoot '..\deployment\deploymentSettings.json')
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$basis = $BasisUrl.TrimEnd('/')

$webs = (Get-Content (Join-Path $root 'konfiguration\webs.json') -Raw -Encoding UTF8 | ConvertFrom-Json).webs
$vars = Get-Content (Join-Path $root 'deployment\umgebungsvariablen.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$vorlage = Get-Content (Join-Path $root 'deployment\deploymentSettings.vorlage.json') -Raw -Encoding UTF8 | ConvertFrom-Json

$zuordnung = $null
if (Test-Path $EmpfaengerZuordnungDatei) {
    $zuordnung = Get-Content $EmpfaengerZuordnungDatei -Raw -Encoding UTF8
    $null = $zuordnung | ConvertFrom-Json   # Prüfen, ob gültiges JSON
} else {
    Write-Warning "Keine Empfängerzuordnung gefunden ($EmpfaengerZuordnungDatei). Mails an Einzelpersonen gehen an den Ersatzempfänger."
}

# Unbekannte Schlüssel melden (Tippfehler oder Variable gibt es in der Solution nicht mehr)
$bekannt = @($vars | ForEach-Object { $_.schema })
foreach ($k in @($ListenAbweichungen.Keys) + @($Ansichten.Keys)) {
    if ($bekannt -notcontains $k) {
        throw "Umgebungsvariable '$k' gibt es in der Solution nicht (siehe deployment\umgebungsvariablen.json)."
    }
}

$werte = @{}
foreach ($v in $vars) {
    $s = $v.schema
    if ($s -like '*_Web_*') {
        $rel = $webs.$s
        $werte[$s] = if ([string]::IsNullOrEmpty($rel)) { $basis } else { "$basis/$rel" }
    } elseif ($s -like '*_Liste_*') {
        $werte[$s] = if ($ListenAbweichungen.ContainsKey($s)) { $ListenAbweichungen[$s] } else { $v.default }
    } elseif ($s -like '*_Ansicht_*') {
        $werte[$s] = if ($Ansichten.ContainsKey($s)) { ([string]$Ansichten[$s]).Trim('{}') } else { $v.default }
    } elseif ($s -like '*_SiteCollectionUrl') { $werte[$s] = $basis }
    elseif ($s -like '*_DienstkontoEMail') { $werte[$s] = $DienstkontoEMail }
    elseif ($s -like '*_FehlerEmpfaenger') { $werte[$s] = $FehlerEmpfaenger }
    elseif ($s -like '*_Ersatzempfaenger') { $werte[$s] = $Ersatzempfaenger }
    elseif ($s -like '*_TestmodusEmpfaenger') { $werte[$s] = $TestmodusEmpfaenger }
    elseif ($s -like '*_EmpfaengerZuordnung') { $werte[$s] = if ($zuordnung) { ($zuordnung | ConvertFrom-Json | ConvertTo-Json -Compress -Depth 5) } else { $v.default } }
    else { $werte[$s] = $v.default }
}

foreach ($e in $vorlage.EnvironmentVariables) { $e.Value = [string]$werte[$e.SchemaName] }
foreach ($v in $vars) {
    if ($v.required -and [string]::IsNullOrWhiteSpace([string]$werte[$v.schema])) {
        Write-Warning "Pflicht-Umgebungsvariable ohne Wert: $($v.schema) – $($v.description)"
    }
}
foreach ($c in $vorlage.ConnectionReferences) {
    if ($c.ConnectorId -like '*shared_sharepointonline') { $c.ConnectionId = $SharePointConnectionId }
    if ($c.ConnectorId -like '*shared_office365') { $c.ConnectionId = $OutlookConnectionId }
}

$json = $vorlage | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText([System.IO.Path]::GetFullPath($Ausgabe), $json, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Bereitstellungsdatei geschrieben: $Ausgabe"
if ($TestmodusEmpfaenger) { Write-Host "TESTMODUS aktiv: alle Mails gehen nur an $TestmodusEmpfaenger" -ForegroundColor Yellow }
