<#
.SYNOPSIS
    Importiert die BS-BF-Solution mit der Power Platform CLI (pac) in eine Umgebung.

.DESCRIPTION
    Voraussetzungen:
      - Power Platform CLI installiert (https://aka.ms/PowerPlatformCLI)
      - deployment\deploymentSettings.json aus New-DeploymentSettings.ps1
    Die Anmeldung erfolgt interaktiv mit dem eigenen Konto (delegiert).
    Die Flows werden ausgeschaltet importiert. Mit -FlowsEinschalten werden sie nach dem Import eingeschaltet
    (nur sinnvoll, wenn die Verbindungs-IDs in der Bereitstellungsdatei gesetzt sind).

.EXAMPLE
    .\Import-BSBFSolution.ps1 -UmgebungsUrl "https://contoso-dev.crm4.dynamics.com"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string] $UmgebungsUrl,

    [string] $Solution = '',

    [string] $Einstellungen = (Join-Path $PSScriptRoot '..\deployment\deploymentSettings.json'),

    [switch] $FlowsEinschalten
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
if (-not $Solution) {
    $Solution = Get-ChildItem (Join-Path $root 'solution') -Filter '*.zip' | Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not (Get-Command pac -ErrorAction SilentlyContinue)) {
    throw 'Power Platform CLI (pac) nicht gefunden. Installation: https://aka.ms/PowerPlatformCLI'
}
if (-not (Test-Path $Einstellungen)) {
    throw "Bereitstellungsdatei fehlt: $Einstellungen – zuerst New-DeploymentSettings.ps1 ausführen."
}

pac auth create --environment $UmgebungsUrl
if ($LASTEXITCODE -ne 0) { throw 'Anmeldung fehlgeschlagen.' }

$argumente = @('solution', 'import', '--path', $Solution, '--settings-file', $Einstellungen, '--async', '--max-async-wait-time', '60')
if ($FlowsEinschalten) { $argumente += '--activate-plugins' }
& pac @argumente
if ($LASTEXITCODE -ne 0) { throw 'Import fehlgeschlagen.' }
Write-Host 'Import abgeschlossen.' -ForegroundColor Green
