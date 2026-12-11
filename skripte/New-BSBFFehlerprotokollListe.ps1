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
      (die Liste erhält dafür eigene Berechtigungen, die bestehenden werden kopiert). Alle anderen Konten und
      Gruppen mit Schreibrecht (außer Vollzugriff und -Bearbeiter) werden auf Lesen gesetzt: Nur die Flows sollen
      Einträge anlegen. Mit -SchreibrechteBelassen bleibt das aus.
    - Spalte Benachrichtigt: setzt der Flow „Fehlerbenachrichtigung“ nach dem Versand der Sammelmail auf Ja.

    Spalten (interne Namen, müssen so heißen – die Flows schreiben genau diese):
      Title (Anzeige "Flow"), Zeitpunkt, Unterweb, Liste, Fehlermeldung, Ausfuehrung, ElementLink, FlowId, LaufId,
      Umgebung, Bearbeitungsstatus, Bemerkung, Benachrichtigt

    Nach dem Anlegen: Titel (oder GUID) der Liste in die Umgebungsvariable bsbf_FehlerprotokollListe eintragen
    (Standard "Flow-Fehlerprotokoll" passt, wenn der Titel nicht geändert wird).

.EXAMPLE
    .\New-BSBFFehlerprotokollListe.ps1 -SiteUrl "https://contoso.sharepoint.com/sites/BS-BF" `
        -ClientId "00000000-0000-0000-0000-000000000000" -Dienstkonto "svc-flow@contoso.com" `
        -Bearbeiter "admin1@contoso.com", "admin2@contoso.com"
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
    [string] $Dienstkonto = '',

    # Optional: Personen (UPN), die Fehler bearbeiten (Bearbeitungsstatus, Bemerkung) – erhalten Mitwirken
    [string[]] $Bearbeiter = @(),

    # Schreibrechte anderer Konten nicht auf Lesen setzen
    [switch] $SchreibrechteBelassen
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
    # Vom Flow „Fehlerbenachrichtigung“ gesetzt; indiziert, weil der Flow danach filtert
    '<Field Type="Boolean" Name="Benachrichtigt" StaticName="Benachrichtigt" DisplayName="Benachrichtigt" Indexed="TRUE"><Default>0</Default></Field>'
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
    if ($name -eq 'Benachrichtigt') {
        # Bereits vorhandene Einträge gelten als gemeldet (sonst kämen sie alle in der ersten Sammelmail)
        $alt = @(Get-PnPListItem -List $liste -PageSize 500 -Fields 'ID')
        if ($alt.Count -gt 0) {
            $batch = New-PnPBatch
            foreach ($e in $alt) { Set-PnPListItem -List $liste -Identity $e.Id -Values @{ Benachrichtigt = $true } -Batch $batch | Out-Null }
            Invoke-PnPBatch -Batch $batch
            Write-Host "  $($alt.Count) vorhandene Einträge als benachrichtigt markiert"
        }
    }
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

# ------------------------------------------------------------------ Berechtigungen
if ($Dienstkonto) {
    $liste = Get-PnPList -Identity $liste.Id -Includes HasUniqueRoleAssignments
    if (-not $liste.HasUniqueRoleAssignments) {
        Set-PnPList -Identity $liste -BreakRoleInheritance -CopyRoleAssignments | Out-Null
    }
    # Rollennamen sprachunabhängig über den Rollentyp ermitteln
    $rollen = Get-PnPRoleDefinition
    $mitwirken = ($rollen | Where-Object { $_.RoleTypeKind -eq 'Contributor' } | Select-Object -First 1).Name
    $lesen = ($rollen | Where-Object { $_.RoleTypeKind -eq 'Reader' } | Select-Object -First 1).Name
    $berechtigt = @($Dienstkonto) + $Bearbeiter | ForEach-Object { $_.ToLowerInvariant() }

    # Zuerst Dienstkonto und Bearbeiter berechtigen – danach erst andere herabstufen
    foreach ($konto in @($Dienstkonto) + $Bearbeiter) {
        Set-PnPListPermission -Identity $liste -User $konto -AddRole $mitwirken | Out-Null
        Write-Host "$konto hat '$mitwirken' auf der Liste." -ForegroundColor Green
    }

    if (-not $SchreibrechteBelassen) {
        # Wer außer Vollzugriff, Dienstkonto und Bearbeitern Einträge anlegen darf, wird auf Lesen gesetzt.
        # Direkt an der Rollenzuweisung (CSOM), ohne Konten neu aufzulösen – verwaiste oder migrierte Konten
        # (z. B. i:0#.w|buero\…) brechen das Skript so nicht ab.
        $ctx = Get-PnPContext
        $leseRolle = Get-PnPRoleDefinition -Identity $lesen
        $kannSchreiben = @{}
        foreach ($r in $rollen) {
            Get-PnPProperty -ClientObject $r -Property BasePermissions | Out-Null
            $kannSchreiben[$r.Name] = $r.BasePermissions.Has([Microsoft.SharePoint.Client.PermissionKind]::AddListItems)
        }
        foreach ($ra in @(Get-PnPProperty -ClientObject $liste -Property RoleAssignments)) {
            Get-PnPProperty -ClientObject $ra -Property Member, RoleDefinitionBindings | Out-Null
            if ($ra.RoleDefinitionBindings | Where-Object { $_.RoleTypeKind -eq 'Administrator' }) { continue }
            $login = $ra.Member.LoginName.ToLowerInvariant()
            if ($berechtigt | Where-Object { $login.EndsWith("|$_") -or $login -eq $_ }) { continue }
            $schreib = @($ra.RoleDefinitionBindings | Where-Object { $kannSchreiben[$_.Name] })
            if ($schreib.Count -eq 0) { continue }
            try {
                # erst Lesen geben, dann Schreibrollen entfernen (eine Zuweisung ohne Rolle ist nicht zulässig)
                if (-not ($ra.RoleDefinitionBindings | Where-Object { $_.Name -eq $lesen })) {
                    $ra.RoleDefinitionBindings.Add($leseRolle)
                }
                foreach ($rd in $schreib) { $ra.RoleDefinitionBindings.Remove($rd) }
                $ra.Update()
                $ctx.ExecuteQuery()
                Write-Host "  $($ra.Member.Title): $(($schreib | ForEach-Object Name) -join ', ') → $lesen" -ForegroundColor Yellow
            } catch {
                Write-Warning "Konnte Rechte von '$($ra.Member.Title)' ($($ra.Member.LoginName)) nicht ändern: $($_.Exception.Message)"
            }
        }
    }
} else {
    Write-Warning 'Ohne -Dienstkonto erbt die Liste die Rechte der Website: Alle Mitglieder können Einträge anlegen.'
}

$liste = Get-PnPList -Identity $liste.Id
Write-Host ''
Write-Host "Fertig. Liste: $($liste.Title)  GUID: $($liste.Id)" -ForegroundColor Green
Write-Host "Umgebungsvariable bsbf_FehlerprotokollListe = '$($liste.Title)' (oder die GUID)."
