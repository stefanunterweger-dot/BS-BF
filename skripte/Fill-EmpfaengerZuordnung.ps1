<#
.SYNOPSIS
    Ermittelt zu allen Windows-Konten, die in den alten Workflows als Mail-Empfänger eingetragen waren,
    die E-Mail-Adresse und schreibt die Empfängerzuordnung (JSON) für die Umgebungsvariable bsbf_EmpfaengerZuordnung.

.DESCRIPTION
    Quelle "AD":    Windows-Konto -> SID -> LDAP-Bindung über die SID (funktioniert über Domänenvertrauensstellungen,
                    kein RSAT-Modul nötig). Muss auf einem domänenverbundenen Rechner laufen.
    Quelle "Graph": Microsoft Graph mit dem angemeldeten Benutzer (delegierte Berechtigung User.Read.All),
                    Suche über onPremisesSamAccountName. Benötigt das Modul Microsoft.Graph.Users.

    Nicht gefundene Konten bleiben leer; Mails an diese Empfänger gehen an den Ersatzempfänger.
    Einzelne Adressen können mit -Zusatz überschrieben werden.

.EXAMPLE
    .\Fill-EmpfaengerZuordnung.ps1 -Quelle AD
.EXAMPLE
    .\Fill-EmpfaengerZuordnung.ps1 -Quelle Graph -Zusatz @{ 'org\dienst_sp6p1_nintex' = 'postfach@contoso.com' }
#>
[CmdletBinding()]
param(
    [ValidateSet('AD', 'Graph')]
    [string] $Quelle = 'AD',

    [hashtable] $Zusatz = @{},

    [string] $Ausgabe = (Join-Path $PSScriptRoot '..\deployment\empfaengerzuordnung.json')
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$konten = (Get-Content (Join-Path $root 'konfiguration\empfaenger-konten.json') -Raw -Encoding UTF8 | ConvertFrom-Json).konten

if ($Quelle -eq 'Graph') {
    if (-not (Get-MgContext)) {
        Connect-MgGraph -Scopes 'User.Read.All' -NoWelcome
    }
}

function Get-MailAusAD([string] $konto) {
    try {
        $sid = (New-Object System.Security.Principal.NTAccount($konto)).Translate([System.Security.Principal.SecurityIdentifier]).Value
        $eintrag = [ADSI]"LDAP://<SID=$sid>"
        $mail = [string]$eintrag.Properties['mail'].Value
        return $mail
    } catch {
        return ''
    }
}

function Get-MailAusGraph([string] $konto) {
    $sam = $konto.Split('\')[-1]
    try {
        $u = Get-MgUser -Filter "onPremisesSamAccountName eq '$sam'" -ConsistencyLevel eventual -CountVariable anzahl -Property mail, userPrincipalName -Top 2
        if (@($u).Count -eq 1) { return [string]$u.Mail }
        if (@($u).Count -gt 1) { Write-Warning "$konto ist nicht eindeutig (mehrere Treffer) – bitte über -Zusatz festlegen." }
    } catch {
        Write-Warning "$konto : $($_.Exception.Message)"
    }
    return ''
}

$ergebnis = [ordered]@{}
$fehlend = @()
foreach ($k in $konten) {
    if ($Zusatz.ContainsKey($k)) { $ergebnis[$k] = $Zusatz[$k]; continue }
    $mail = if ($Quelle -eq 'AD') { Get-MailAusAD $k } else { Get-MailAusGraph $k }
    $ergebnis[$k] = $mail
    if (-not $mail) { $fehlend += $k }
}

$json = $ergebnis | ConvertTo-Json -Depth 3
$pfad = [System.IO.Path]::GetFullPath($Ausgabe)
New-Item -ItemType Directory -Force -Path (Split-Path $pfad) | Out-Null
[System.IO.File]::WriteAllText($pfad, $json, (New-Object System.Text.UTF8Encoding($false)))
Write-Host ("Empfängerzuordnung geschrieben: {0} ({1} Konten, {2} ohne Adresse)" -f $pfad, $konten.Count, $fehlend.Count)
if ($fehlend) {
    Write-Warning ("Ohne Adresse (gehen an den Ersatzempfänger): " + ($fehlend -join ', '))
}
