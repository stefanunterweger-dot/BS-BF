<#
.SYNOPSIS
    Exportiert alle Nintex- und SharePoint-Designer-Workflows (SP-2010- und SP-2013-Plattform)
    einer SharePoint-2016-Websitesammlung inkl. aller Unterwebs, Listen und Inhaltstypen.

.DESCRIPTION
    Läuft auf einem SharePoint-2016-Server (Server-Objektmodell) und erzeugt pro Lauf
    einen Exportordner plus ZIP-Datei:

      ExportInfo.json                    Laufparameter, Farm-Build, Zeitstempel
      Inventory.csv / Inventory.json     Gesamtübersicht aller gefundenen Workflows
      Export.log                         Protokoll
      RootWeb_wfpub\...                  global wiederverwendbare Workflows (_catalogs/wfpub)
      Webs\W<NNN>_<Web>\
        WebInfo.json                     URL, Titel, Vorlage des Webs
        Nintex\*.nwf                     Nintex-Workflows (Export über Nintex Workflow Web Service)
        Raw_Workflows\...                SPD-2010-Workflows (.xoml, .xoml.rules, .xoml.wfconfig.xml, .xsn)
        Raw_NintexWorkflows\...          Rohdateien der versteckten Nintex-Bibliothek (Fallback)
        Raw_wfsvc\...                    SPD-2013-Rohdateien (workflow.xaml, Formulare)
        SPD2013\<Name>\workflow.xaml     SPD-2013-Definitionen über Workflow Manager (+ Definition.json)
        SPD2013\Subscriptions.json       SPD-2013-Zuordnungen (Liste, Start-Optionen, Task-/History-Liste)
        Lists\<Liste>\ListSchema.json    Spalten + Inhaltstypen (nur Listen mit Workflows)
        Lists\<Liste>\SchemaXml.xml      vollständiges Listenschema

.NOTES
    Version : 1.0
    Ausführen in der "SharePoint 2016 Management Shell" (als Administrator) mit einem Konto, das
      - Farm-Administrator ist (oder SPShellAdmin auf der Inhaltsdatenbank) UND
      - Websitesammlungsadministrator der Quell-Websitesammlung ist (für den Nintex Web Service).
    HTTP 401 beim Nintex-Export direkt vom Server: Loopback-Check prüfen
    (Registry BackConnectionHostNames) oder $NintexUseDefaultCredentials = $false setzen.
    Das Skript ändert nichts im Quellsystem – es liest nur.
#>

# =====================================================================================
#  KONFIGURATION
# =====================================================================================

# Quell-Websitesammlung (SharePoint 2016)
$SiteCollectionUrl           = "https://connect.oebb.at/sites/bs-bf"

# Zielordner für den Export (kurz halten – Windows-Pfadlänge max. 260 Zeichen)
$ExportRootPath              = "C:\Temp\WFExport"

# Umfang
$IncludeSubWebs              = $true    # $true = alle Unterwebs, $false = nur Root-Web
$ExportNintex                = $true    # Nintex-Workflows als .nwf exportieren
$ExportSPD2010               = $true    # SharePoint-Designer-2010-Workflows
$ExportSPD2013               = $true    # SharePoint-Designer-2013-Workflows (Workflow Manager)
$ExportOotbAssociations      = $true    # OOTB-Workflows (Genehmigung, Feedback, Dreistufig ...) als Metadaten ins Inventar
$ExportGloballyReusable      = $true    # global wiederverwendbare Workflows aus _catalogs/wfpub (Root-Web)
$ExportRawLibraries          = $true    # Rohdateien der versteckten Workflow-Bibliotheken mitsichern
$ExportListSchemas           = $true    # Spalten/Inhaltstypen aller Listen mit Workflows (wichtig für den Nachbau)
$IncludePreviousVersions     = $false   # Zuordnungen "(Previous Version: ...)" mitnehmen

# Nintex Workflow Web Service (/_vti_bin/NintexWorkflow/Workflow.asmx)
$NintexUseDefaultCredentials = $true    # $true = angemeldetes Windows-Konto, $false = $NintexCredential verwenden
$NintexCredential            = $null    # leer lassen -> Abfrage per Get-Credential, wenn oben $false
$NintexRequestTimeoutSec     = 120
$IgnoreSslErrors             = $false   # nur für Testsysteme mit selbstsignierten Zertifikaten

# Ausgabe
$CreateZip                   = $true    # Exportordner am Ende als ZIP packen

# Erweitert
$RawLibraryFolders           = @('Workflows', 'NintexWorkflows', 'wfsvc')   # versteckte Bibliotheken pro Web
$NintexLibraryFolder         = 'NintexWorkflows'                            # Nintex-Bibliothek (Erkennungshilfe)
$PreviousVersionPattern      = '\((Previous Version|Vorherige Version)'
$KeepHiddenFields            = @('ID', 'ContentType', 'ContentTypeId', 'FileLeafRef', 'FileRef', '_ModerationStatus', '_UIVersionString')
$RawNameLength               = 80       # max. Länge für Datei-/Ordnernamen der Rohdaten

# =====================================================================================
#  AB HIER NICHTS ÄNDERN
# =====================================================================================

$ScriptVersion         = '1.0'
$ErrorActionPreference = 'Continue'
$ProgressPreference    = 'SilentlyContinue'

$script:Inventory            = New-Object System.Collections.ArrayList
$script:NintexExported       = @{}
$script:SkippedPrevious      = 0
$script:ListsScanned         = 0
$script:CurrentWebFolderRel  = ''
$script:RunFolder            = Join-Path $ExportRootPath ("WFExport_{0}" -f (Get-Date -Format 'yyyyMMdd_HHmmss'))
$script:LogFile              = Join-Path $script:RunFolder 'Export.log'

[void][System.IO.Directory]::CreateDirectory($script:RunFolder)

# -------------------------------------------------------------------------------------
#  Hilfsfunktionen
# -------------------------------------------------------------------------------------

function Write-Log {
    param(
        [string]$Message,
        [ValidateSet('INFO', 'WARN', 'ERROR', 'OK')][string]$Level = 'INFO'
    )
    $line  = "{0} [{1,-5}] {2}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Level, $Message
    $color = switch ($Level) { 'WARN' { 'Yellow' } 'ERROR' { 'Red' } 'OK' { 'Green' } default { 'Gray' } }
    Write-Host $line -ForegroundColor $color
    Add-Content -Path $script:LogFile -Value $line -Encoding UTF8
}

function Get-SafeName {
    param([string]$Name, [int]$MaxLength = 60)
    if ([string]::IsNullOrWhiteSpace($Name)) { return '_' }
    $safe = $Name -replace '[\\/:*?"<>|]', '_'
    $safe = $safe -replace '[\x00-\x1F]', ''
    $safe = $safe.Trim().TrimEnd('.')
    if ($safe.Length -gt $MaxLength) {
        # Mehrteilige Endungen wie ".xoml.wfconfig.xml" beim Kürzen erhalten
        $suffix = ''
        $dot = $safe.IndexOf('.')
        if ($dot -gt 0) {
            $suffix = $safe.Substring($dot)
            if ($suffix.Length -gt 25) { $suffix = [System.IO.Path]::GetExtension($safe) }
        }
        if ($suffix.Length -ge $MaxLength) { $suffix = '' }
        $safe = $safe.Substring(0, $MaxLength - $suffix.Length).TrimEnd() + $suffix
    }
    if ([string]::IsNullOrWhiteSpace($safe)) { $safe = '_' }
    return $safe
}

function Get-UniquePath {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $Path }
    $dir  = Split-Path -Path $Path -Parent
    $leaf = Split-Path -Path $Path -Leaf
    $ext  = [System.IO.Path]::GetExtension($leaf)
    $base = [System.IO.Path]::GetFileNameWithoutExtension($leaf)
    $i = 2
    do {
        $candidate = Join-Path $dir ("{0}_{1}{2}" -f $base, $i, $ext)
        $i++
    } while (Test-Path -LiteralPath $candidate)
    return $candidate
}

function Get-RelativePath {
    param([string]$FullPath)
    if ($FullPath.StartsWith($script:RunFolder, [System.StringComparison]::OrdinalIgnoreCase)) {
        return $FullPath.Substring($script:RunFolder.Length).TrimStart('\')
    }
    return $FullPath
}

function Save-TextFile {
    param([string]$Path, [string]$Content)
    [void][System.IO.Directory]::CreateDirectory((Split-Path -Path $Path -Parent))
    if ($null -eq $Content) { $Content = '' }
    [System.IO.File]::WriteAllText($Path, $Content, (New-Object System.Text.UTF8Encoding($false)))
}

function Save-Json {
    param($Object, [string]$Path, [int]$Depth = 6)
    Save-TextFile -Path $Path -Content (ConvertTo-Json -InputObject $Object -Depth $Depth)
}

function Get-ListTitleById {
    param($Web, $ListId)
    if ([string]::IsNullOrWhiteSpace([string]$ListId)) { return '' }
    try { return $Web.Lists[[guid]$ListId].Title } catch { return [string]$ListId }
}

function Get-WebErrorText {
    param($ErrorRecord)
    $msg = $ErrorRecord.Exception.Message
    try {
        $resp = $ErrorRecord.Exception.Response
        if ($null -ne $resp) {
            $status = [int]$resp.StatusCode
            $reader = New-Object System.IO.StreamReader($resp.GetResponseStream())
            $text   = $reader.ReadToEnd()
            $reader.Close()
            if ($text -match '(?s)<faultstring[^>]*>(.*?)</faultstring>') { $msg = "HTTP $status - $($Matches[1].Trim())" }
            else { $msg = "HTTP $status - $msg" }
            if ($status -eq 401) { $msg += ' (Berechtigung bzw. Loopback-Check prüfen)' }
            if ($status -eq 404) { $msg += ' (Nintex Web Service auf diesem Web nicht gefunden)' }
        }
    } catch { }
    return $msg
}

# -------------------------------------------------------------------------------------
#  Inventar
# -------------------------------------------------------------------------------------

function New-InventoryRecord {
    param(
        [string]$Type,
        [string]$Scope,
        $Web,
        $List = $null,
        [string]$ContentTypeName = '',
        [string]$WorkflowName,
        [string]$WorkflowId = '',
        [string]$TemplateName = ''
    )
    $listTitle = ''
    $listUrl   = ''
    if ($null -ne $List) {
        $listTitle = $List.Title
        $listUrl   = $List.RootFolder.ServerRelativeUrl
    }
    $rec = [pscustomobject][ordered]@{
        Type             = $Type
        Scope            = $Scope
        WebUrl           = $Web.Url
        WebTitle         = $Web.Title
        ListTitle        = $listTitle
        ListUrl          = $listUrl
        ContentType      = $ContentTypeName
        WorkflowName     = $WorkflowName
        WorkflowId       = $WorkflowId
        TemplateName     = $TemplateName
        Enabled          = ''
        AllowManual      = ''
        AutoStartCreate  = ''
        AutoStartChange  = ''
        RunningInstances = ''
        TaskList         = ''
        HistoryList      = ''
        Created          = ''
        Modified         = ''
        ExportStatus     = ''
        ExportFile       = ''
        Note             = ''
        InstantiationUrl = ''
        AssociationData  = ''
        WebFolder        = $script:CurrentWebFolderRel
    }
    [void]$script:Inventory.Add($rec)
    return $rec
}

function Get-AssociationKind {
    param($Assoc, $NintexFolderNames)
    $probe = ''
    foreach ($p in @('InstantiationUrl', 'AssociationUrl', 'ModificationUrl', 'StatusUrl', 'AssociationData', 'SoapXml')) {
        try { $probe += ' ' + [string]$Assoc.$p } catch { }
    }
    if ($probe -match 'NintexWorkflow|Nintex\.Workflow|nintex\.com') { return 'Nintex' }
    if ($null -ne $NintexFolderNames -and $NintexFolderNames.Contains([string]$Assoc.Name)) { return 'Nintex' }

    $isDeclarative = $false
    try { $isDeclarative = [bool]$Assoc.IsDeclarative } catch { }
    if (-not $isDeclarative) {
        try { $isDeclarative = [bool]$Assoc.BaseTemplate.IsDeclarative } catch { }
    }
    if ($isDeclarative) { return 'SPD2010' }
    return 'OOTB/Code'
}

function Add-AssociationRecord {
    param(
        $Assoc,
        $Web,
        [string]$Scope,
        $List = $null,
        [string]$ContentTypeName = '',
        $NintexFolderNames
    )
    $name = [string]$Assoc.Name
    if (-not $IncludePreviousVersions -and $name -match $PreviousVersionPattern) {
        $script:SkippedPrevious++
        return $null
    }

    $kind = Get-AssociationKind -Assoc $Assoc -NintexFolderNames $NintexFolderNames
    if ($kind -eq 'Nintex'    -and -not $ExportNintex)           { return $null }
    if ($kind -eq 'SPD2010'   -and -not $ExportSPD2010)          { return $null }
    if ($kind -eq 'OOTB/Code' -and -not $ExportOotbAssociations) { return $null }

    $templateName = ''
    try { if ($null -ne $Assoc.BaseTemplate) { $templateName = $Assoc.BaseTemplate.Name } } catch { }

    $rec = New-InventoryRecord -Type $kind -Scope $Scope -Web $Web -List $List -ContentTypeName $ContentTypeName `
                               -WorkflowName $name -WorkflowId ([string]$Assoc.Id) -TemplateName $templateName
    try {
        $rec.Enabled          = $Assoc.Enabled
        $rec.AllowManual      = $Assoc.AllowManual
        $rec.AutoStartCreate  = $Assoc.AutoStartCreate
        $rec.AutoStartChange  = $Assoc.AutoStartChange
        $rec.RunningInstances = $Assoc.RunningInstances
        $rec.TaskList         = [string]$Assoc.TaskListTitle
        $rec.HistoryList      = [string]$Assoc.HistoryListTitle
        $rec.Created          = $Assoc.Created.ToString('yyyy-MM-dd HH:mm:ss')
        $rec.Modified         = $Assoc.Modified.ToString('yyyy-MM-dd HH:mm:ss')
        $rec.InstantiationUrl = [string]$Assoc.InstantiationUrl
        $rec.AssociationData  = [string]$Assoc.AssociationData
    } catch {
        $rec.Note = "Metadaten unvollständig: $($_.Exception.Message)"
    }
    if ($kind -eq 'OOTB/Code') {
        $rec.ExportStatus = 'NUR METADATEN'
        $rec.Note = 'OOTB-/Code-Workflow – Konfiguration steht in AssociationData (Inventory.json).'
    }
    return $rec
}

# -------------------------------------------------------------------------------------
#  Nintex
# -------------------------------------------------------------------------------------

function Invoke-NintexExport {
    param([string]$WebUrl, [string]$WorkflowName, [string]$ListName, [string]$WorkflowType)

    $endpoint = $WebUrl.TrimEnd('/') + '/_vti_bin/NintexWorkflow/Workflow.asmx'
    $wfName   = [System.Security.SecurityElement]::Escape($WorkflowName)
    $lstName  = [System.Security.SecurityElement]::Escape($ListName)
    $wfType   = [System.Security.SecurityElement]::Escape($WorkflowType)

    $envelope = @"
<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <ExportWorkflow xmlns="http://nintex.com">
      <workflowName>$wfName</workflowName>
      <listName>$lstName</listName>
      <workflowType>$wfType</workflowType>
    </ExportWorkflow>
  </soap:Body>
</soap:Envelope>
"@

    $params = @{
        Uri             = $endpoint
        Method          = 'Post'
        Body            = [System.Text.Encoding]::UTF8.GetBytes($envelope)
        ContentType     = 'text/xml; charset=utf-8'
        Headers         = @{ SOAPAction = '"http://nintex.com/ExportWorkflow"' }
        UseBasicParsing = $true
        TimeoutSec      = $NintexRequestTimeoutSec
    }
    if ($NintexUseDefaultCredentials) { $params['UseDefaultCredentials'] = $true }
    else                              { $params['Credential'] = $NintexCredential }

    $resp    = Invoke-WebRequest @params
    $content = ([string]$resp.Content).TrimStart([char]0xFEFF)
    [xml]$xml = $content
    $node = $xml.SelectSingleNode("//*[local-name()='ExportWorkflowResult']")
    if ($null -eq $node -or [string]::IsNullOrWhiteSpace($node.InnerText)) {
        throw 'Leere Antwort vom Nintex Web Service.'
    }
    return $node.InnerText
}

function Export-NintexRecord {
    param($Record, $Web, [string]$TargetFolder, [string]$RootWebUrl)

    $name     = $Record.WorkflowName
    $webUrl   = $Web.Url
    $attempts = New-Object System.Collections.ArrayList

    switch ($Record.Scope) {
        'Site' {
            $key    = "site|$($Web.ID)|$name"
            $prefix = 'Site'
            [void]$attempts.Add(@($webUrl, '', 'site'))
        }
        'List' {
            $key    = "list|$($Web.ID)|$($Record.ListTitle)|$name"
            $prefix = 'List_' + $Record.ListTitle
            [void]$attempts.Add(@($webUrl, $Record.ListTitle, 'list'))
        }
        default {
            # Wiederverwendbare Workflows (an Inhaltstyp gebunden) – mehrere Varianten probieren
            $key    = "reusable|$name"
            $prefix = 'Reusable'
            foreach ($u in (@($webUrl, $RootWebUrl) | Select-Object -Unique)) {
                [void]$attempts.Add(@($u, '', 'reusable'))
                if ($Record.ListTitle) { [void]$attempts.Add(@($u, $Record.ListTitle, 'reusable')) }
                [void]$attempts.Add(@($u, '', 'globallyreusable'))
            }
        }
    }

    if ($script:NintexExported.ContainsKey($key)) {
        $Record.ExportStatus = 'OK (bereits exportiert)'
        $Record.ExportFile   = $script:NintexExported[$key]
        return
    }

    $lastError = ''
    foreach ($a in $attempts) {
        try {
            $nwf      = Invoke-NintexExport -WebUrl $a[0] -WorkflowName $name -ListName $a[1] -WorkflowType $a[2]
            $fileName = (Get-SafeName ("{0}_{1}" -f $prefix, $name) 100) + '.nwf'
            $path     = Get-UniquePath (Join-Path $TargetFolder $fileName)
            Save-TextFile -Path $path -Content $nwf
            $rel = Get-RelativePath $path
            $Record.ExportStatus = 'OK'
            $Record.ExportFile   = $rel
            $Record.Note         = "Nintex-Typ: $($a[2])"
            $script:NintexExported[$key] = $rel
            Write-Log "  Nintex exportiert: $name -> $rel" 'OK'
            return
        } catch {
            $lastError = "[$($a[2]) @ $($a[0])] " + (Get-WebErrorText $_)
        }
    }
    $Record.ExportStatus = 'FEHLER'
    $Record.Note         = $lastError
    Write-Log "  Nintex-Export fehlgeschlagen: $name - $lastError" 'ERROR'
}

# -------------------------------------------------------------------------------------
#  Rohdaten (versteckte Bibliotheken)
# -------------------------------------------------------------------------------------

function Export-SPFolderRecursive {
    param($Folder, [string]$TargetPath)
    $count = 0
    foreach ($file in @($Folder.Files)) {
        try {
            [void][System.IO.Directory]::CreateDirectory($TargetPath)
            $bytes = $file.OpenBinary()
            [System.IO.File]::WriteAllBytes((Join-Path $TargetPath (Get-SafeName $file.Name $RawNameLength)), $bytes)
            $count++
        } catch {
            Write-Log "  Datei nicht exportierbar: $($file.ServerRelativeUrl) - $($_.Exception.Message)" 'WARN'
        }
    }
    foreach ($sub in @($Folder.SubFolders)) {
        if ($sub.Name -eq 'Forms') { continue }
        $count += Export-SPFolderRecursive -Folder $sub -TargetPath (Join-Path $TargetPath (Get-SafeName $sub.Name $RawNameLength))
    }
    return $count
}

# -------------------------------------------------------------------------------------
#  SharePoint Designer 2013 (Workflow Manager)
# -------------------------------------------------------------------------------------

function Export-SPD2013Workflows {
    param($Web, [string]$WebFolder, $ListIdSet)

    $wfm = $null
    try {
        $wfm = New-Object Microsoft.SharePoint.WorkflowServices.WorkflowServicesManager -ArgumentList $Web
    } catch {
        Write-Log "  SPD 2013: WorkflowServicesManager nicht verfügbar ($($_.Exception.Message))" 'WARN'
        return
    }
    if ($wfm.IsConnected -eq $false) {
        Write-Log '  SPD 2013: Workflow Manager nicht verbunden – übersprungen.'
        return
    }

    try {
        $depSvc = $wfm.GetWorkflowDeploymentService()
        $subSvc = $wfm.GetWorkflowSubscriptionService()
        $defs   = @($depSvc.EnumerateDefinitions($false))
    } catch {
        Write-Log "  SPD 2013: Definitionen nicht lesbar ($($_.Exception.Message))" 'WARN'
        return
    }

    $subs = @{}
    try {
        foreach ($s in @($subSvc.EnumerateSubscriptions())) { $subs[[string]$s.Id] = $s }
    } catch {
        Write-Log "  SPD 2013: Zuordnungen (Web) nicht lesbar ($($_.Exception.Message))" 'WARN'
    }
    if ($defs.Count -gt 0) {
        foreach ($l in @($Web.Lists)) {
            try {
                foreach ($s in @($subSvc.EnumerateSubscriptionsByList($l.ID))) { $subs[[string]$s.Id] = $s }
            } catch { }
        }
    }
    if ($defs.Count -eq 0 -and $subs.Count -eq 0) { return }

    $spdFolder = Join-Path $WebFolder 'SPD2013'
    [void][System.IO.Directory]::CreateDirectory($spdFolder)

    # Definitionen
    $defIndex = @{}
    foreach ($d in $defs) {
        try {
            $dFolder = Get-UniquePath (Join-Path $spdFolder (Get-SafeName $d.DisplayName 60))
            [void][System.IO.Directory]::CreateDirectory($dFolder)
            Save-TextFile -Path (Join-Path $dFolder 'workflow.xaml') -Content $d.Xaml

            $props = [ordered]@{}
            if ($null -ne $d.Properties) { foreach ($k in $d.Properties.Keys) { $props[$k] = $d.Properties[$k] } }
            $info = [ordered]@{
                Id              = [string]$d.Id
                DisplayName     = $d.DisplayName
                Description     = $d.Description
                Published       = $d.Published
                RestrictToType  = $d.RestrictToType
                RestrictToScope = $d.RestrictToScope
                AssociationUrl  = $d.AssociationUrl
                InitiationUrl   = $d.InitiationUrl
                FormField       = $d.FormField
                DraftVersion    = $d.DraftVersion
                Properties      = $props
            }
            Save-Json -Object $info -Path (Join-Path $dFolder 'Definition.json')
            $defIndex[[string]$d.Id] = @{ Def = $d; Folder = $dFolder; Used = $false }
            Write-Log "  SPD 2013 Definition exportiert: $($d.DisplayName)" 'OK'
        } catch {
            Write-Log "  SPD 2013 Definition '$($d.DisplayName)' fehlgeschlagen: $($_.Exception.Message)" 'ERROR'
        }
    }

    # Zuordnungen (Subscriptions)
    $subExport = New-Object System.Collections.ArrayList
    foreach ($s in $subs.Values) {
        $pd = [ordered]@{}
        try { foreach ($k in $s.PropertyDefinitions.Keys) { $pd[$k] = $s.PropertyDefinitions[$k] } } catch { }

        $list  = $null
        $scope = 'Site'
        if ($s.EventSourceId -ne $Web.ID) {
            $scope = 'List'
            try { $list = $Web.Lists[[guid]$s.EventSourceId] } catch { $scope = 'List (nicht gefunden)' }
        }
        if ($null -ne $list) { [void]$ListIdSet.Add($list.ID) }

        $defEntry = $defIndex[[string]$s.DefinitionId]
        $defName  = ''
        if ($null -ne $defEntry) { $defEntry.Used = $true; $defName = $defEntry.Def.DisplayName }

        $rec = New-InventoryRecord -Type 'SPD2013' -Scope $scope -Web $Web -List $list -WorkflowName $s.Name `
                                   -WorkflowId ([string]$s.Id) -TemplateName $defName
        $rec.Enabled         = $s.Enabled
        $rec.TaskList        = Get-ListTitleById -Web $Web -ListId $pd['TaskListId']
        $rec.HistoryList     = Get-ListTitleById -Web $Web -ListId $pd['HistoryListId']
        $eventTypes          = @($s.EventTypes) -join ','
        $rec.AllowManual     = ($eventTypes -match 'WorkflowStart')
        $rec.AutoStartCreate = ($eventTypes -match 'ItemAdded')
        $rec.AutoStartChange = ($eventTypes -match 'ItemUpdated')
        if ($null -ne $defEntry) {
            $rec.ExportStatus = 'OK'
            $rec.ExportFile   = Get-RelativePath $defEntry.Folder
        } else {
            $rec.ExportStatus = 'FEHLER'
            $rec.Note         = "Definition $($s.DefinitionId) nicht gefunden."
        }

        [void]$subExport.Add([ordered]@{
            Id                  = [string]$s.Id
            Name                = $s.Name
            DefinitionId        = [string]$s.DefinitionId
            DefinitionName      = $defName
            EventSourceId       = [string]$s.EventSourceId
            ListTitle           = $rec.ListTitle
            EventTypes          = @($s.EventTypes)
            Enabled             = $s.Enabled
            StatusFieldName     = $s.StatusFieldName
            PropertyDefinitions = $pd
        })
    }
    if ($subExport.Count -gt 0) {
        Save-Json -Object @($subExport) -Path (Join-Path $spdFolder 'Subscriptions.json')
    }

    # Definitionen ohne Zuordnung ebenfalls ins Inventar
    foreach ($entry in $defIndex.Values) {
        if (-not $entry.Used) {
            $rec = New-InventoryRecord -Type 'SPD2013' -Scope 'Definition (ohne Zuordnung)' -Web $Web `
                                       -WorkflowName $entry.Def.DisplayName -WorkflowId ([string]$entry.Def.Id) `
                                       -TemplateName $entry.Def.DisplayName
            $rec.ExportStatus = 'OK'
            $rec.ExportFile   = Get-RelativePath $entry.Folder
        }
    }
}

# -------------------------------------------------------------------------------------
#  Listenschema
# -------------------------------------------------------------------------------------

function Export-ListSchema {
    param($List, [string]$TargetFolder)

    [void][System.IO.Directory]::CreateDirectory($TargetFolder)
    $fields = New-Object System.Collections.ArrayList
    foreach ($f in $List.Fields) {
        if ($f.Hidden -and ($KeepHiddenFields -notcontains $f.InternalName)) { continue }
        $o = [ordered]@{
            Title        = $f.Title
            InternalName = $f.InternalName
            StaticName   = $f.StaticName
            Type         = $f.TypeAsString
            Required     = $f.Required
            ReadOnly     = $f.ReadOnlyField
            Hidden       = $f.Hidden
            FromBaseType = $f.FromBaseType
            Description  = $f.Description
            DefaultValue = $f.DefaultValue
            Group        = $f.Group
        }
        try {
            if ($f -is [Microsoft.SharePoint.SPFieldMultiChoice]) { $o['Choices'] = @($f.Choices) }
            if ($f -is [Microsoft.SharePoint.SPFieldLookup]) {
                $o['LookupListId']        = $f.LookupList
                $o['LookupField']         = $f.LookupField
                $o['AllowMultipleValues'] = $f.AllowMultipleValues
                if ($f.LookupList -and $f.LookupList -ne 'Self') {
                    try { $o['LookupListTitle'] = $List.ParentWeb.Lists[[guid]$f.LookupList].Title } catch { }
                }
            }
            if ($f -is [Microsoft.SharePoint.SPFieldUser])       { $o['SelectionMode'] = [string]$f.SelectionMode }
            if ($f -is [Microsoft.SharePoint.SPFieldCalculated]) { $o['Formula'] = $f.Formula; $o['OutputType'] = [string]$f.OutputType }
        } catch { }
        [void]$fields.Add($o)
    }

    $cts = New-Object System.Collections.ArrayList
    foreach ($ct in $List.ContentTypes) {
        [void]$cts.Add([ordered]@{
            Name   = $ct.Name
            Id     = $ct.Id.ToString()
            Fields = @($ct.FieldLinks | ForEach-Object { $_.Name })
        })
    }

    $info = [ordered]@{
        Title               = $List.Title
        Id                  = [string]$List.ID
        Url                 = $List.RootFolder.ServerRelativeUrl
        BaseTemplate        = [string]$List.BaseTemplate
        BaseType            = [string]$List.BaseType
        ItemCount           = $List.ItemCount
        Hidden              = $List.Hidden
        ContentTypesEnabled = $List.ContentTypesEnabled
        EnableVersioning    = $List.EnableVersioning
        EnableMinorVersions = $List.EnableMinorVersions
        EnableModeration    = $List.EnableModeration
        EnableAttachments   = $List.EnableAttachments
        ContentTypes        = @($cts)
        Fields              = @($fields)
    }
    Save-Json -Object $info -Path (Join-Path $TargetFolder 'ListSchema.json')
    Save-TextFile -Path (Join-Path $TargetFolder 'SchemaXml.xml') -Content $List.SchemaXml
}

# -------------------------------------------------------------------------------------
#  Ein Web verarbeiten
# -------------------------------------------------------------------------------------

function Export-WebWorkflows {
    param($Web, [int]$Index, [int]$Total, [string]$RootWebUrl)

    $webFolder = Join-Path $script:RunFolder ("Webs\W{0:D3}_{1}" -f $Index, (Get-SafeName $Web.Title 20))
    [void][System.IO.Directory]::CreateDirectory($webFolder)
    $script:CurrentWebFolderRel = Get-RelativePath $webFolder
    Write-Log ("Web {0}/{1}: {2}" -f $Index, $Total, $Web.Url)

    Save-Json -Path (Join-Path $webFolder 'WebInfo.json') -Object ([ordered]@{
        Index             = $Index
        Url               = $Web.Url
        ServerRelativeUrl = $Web.ServerRelativeUrl
        Title             = $Web.Title
        Id                = [string]$Web.ID
        Language          = $Web.Language
        WebTemplate       = "{0}#{1}" -f $Web.WebTemplate, $Web.Configuration
        Created           = $Web.Created.ToString('yyyy-MM-dd')
        LastItemModified  = $Web.LastItemModifiedDate.ToString('yyyy-MM-dd HH:mm')
        ListCount         = $Web.Lists.Count
        ExportFolder      = $script:CurrentWebFolderRel
    })

    $listIds    = New-Object 'System.Collections.Generic.HashSet[guid]'
    $webRecords = New-Object System.Collections.ArrayList

    # Ordnernamen der Nintex-Bibliothek als zusätzliche Erkennungshilfe
    $nintexNames = New-Object 'System.Collections.Generic.HashSet[string]' -ArgumentList ([System.StringComparer]::OrdinalIgnoreCase)
    try {
        $nf = $Web.GetFolder($NintexLibraryFolder)
        if ($nf.Exists) { foreach ($sf in @($nf.SubFolders)) { if ($sf.Name -ne 'Forms') { [void]$nintexNames.Add($sf.Name) } } }
    } catch { }

    # 1) Websiteworkflows
    try {
        foreach ($a in @($Web.WorkflowAssociations)) {
            $r = Add-AssociationRecord -Assoc $a -Web $Web -Scope 'Site' -NintexFolderNames $nintexNames
            if ($r) { [void]$webRecords.Add($r) }
        }
    } catch { Write-Log "  Websiteworkflows nicht lesbar: $($_.Exception.Message)" 'WARN' }

    # 2) Websiteinhaltstypen (wiederverwendbare Workflows)
    try {
        foreach ($ct in @($Web.ContentTypes)) {
            foreach ($a in @($ct.WorkflowAssociations)) {
                $r = Add-AssociationRecord -Assoc $a -Web $Web -Scope 'ContentType' -ContentTypeName $ct.Name -NintexFolderNames $nintexNames
                if ($r) { [void]$webRecords.Add($r) }
            }
        }
    } catch { Write-Log "  Inhaltstyp-Workflows nicht lesbar: $($_.Exception.Message)" 'WARN' }

    # 3) Listen + Listeninhaltstypen
    foreach ($list in @($Web.Lists)) {
        $script:ListsScanned++
        try {
            foreach ($a in @($list.WorkflowAssociations)) {
                $r = Add-AssociationRecord -Assoc $a -Web $Web -Scope 'List' -List $list -NintexFolderNames $nintexNames
                if ($r) { [void]$webRecords.Add($r); [void]$listIds.Add($list.ID) }
            }
            foreach ($ct in @($list.ContentTypes)) {
                foreach ($a in @($ct.WorkflowAssociations)) {
                    $r = Add-AssociationRecord -Assoc $a -Web $Web -Scope 'ListContentType' -List $list -ContentTypeName $ct.Name -NintexFolderNames $nintexNames
                    if ($r) { [void]$webRecords.Add($r); [void]$listIds.Add($list.ID) }
                }
            }
        } catch {
            Write-Log "  Liste '$($list.Title)' nicht lesbar: $($_.Exception.Message)" 'WARN'
        }
    }

    # 4) Nintex-Export (.nwf)
    $nintexRecs = @($webRecords | Where-Object { $_.Type -eq 'Nintex' })
    if ($nintexRecs.Count -gt 0) {
        $nFolder = Join-Path $webFolder 'Nintex'
        foreach ($r in $nintexRecs) {
            Export-NintexRecord -Record $r -Web $Web -TargetFolder $nFolder -RootWebUrl $RootWebUrl
        }
    } elseif ($ExportNintex -and $nintexNames.Count -gt 0) {
        Write-Log "  Hinweis: '$NintexLibraryFolder' enthält $($nintexNames.Count) Ordner, aber keine aktive Nintex-Zuordnung wurde erkannt (evtl. nur gespeicherte Workflows) – siehe Rohdaten." 'WARN'
    }

    # 5) Rohdaten der versteckten Workflow-Bibliotheken
    if ($ExportRawLibraries) {
        foreach ($libName in $RawLibraryFolders) {
            try {
                $folder = $Web.GetFolder($libName)
                if ($folder.Exists) {
                    $n = Export-SPFolderRecursive -Folder $folder -TargetPath (Join-Path $webFolder ('Raw_' + (Get-SafeName $libName 30)))
                    if ($n -gt 0) { Write-Log "  Rohdaten '$libName': $n Datei(en)" }
                }
            } catch {
                Write-Log "  Rohdaten '$libName' nicht exportierbar: $($_.Exception.Message)" 'WARN'
            }
        }
    }

    # 6) SPD-2010-Zuordnungen mit Rohdaten-Ordner verknüpfen
    foreach ($r in @($webRecords | Where-Object { $_.Type -eq 'SPD2010' })) {
        $found = $null
        foreach ($candidateName in @($r.WorkflowName, $r.TemplateName)) {
            if ([string]::IsNullOrWhiteSpace($candidateName)) { continue }
            $candidate = Join-Path $webFolder ('Raw_Workflows\' + (Get-SafeName $candidateName $RawNameLength))
            if (Test-Path -LiteralPath $candidate) { $found = $candidate; break }
        }
        if ($found) {
            $r.ExportStatus = 'OK'
            $r.ExportFile   = Get-RelativePath $found
        } else {
            $r.ExportStatus = 'PRÜFEN'
            $r.Note         = 'Workflow-Ordner nicht unter Raw_Workflows dieses Webs gefunden (evtl. wiederverwendbar im Root-Web, global in RootWeb_wfpub oder umbenannt).'
        }
    }

    # 7) SharePoint Designer 2013
    if ($ExportSPD2013) {
        Export-SPD2013Workflows -Web $Web -WebFolder $webFolder -ListIdSet $listIds
    }

    # 8) Listenschemas
    if ($ExportListSchemas -and $listIds.Count -gt 0) {
        foreach ($id in $listIds) {
            try {
                $l = $Web.Lists[$id]
                Export-ListSchema -List $l -TargetFolder (Join-Path $webFolder ('Lists\' + (Get-SafeName $l.Title 40)))
            } catch {
                Write-Log "  Listenschema $id nicht exportierbar: $($_.Exception.Message)" 'WARN'
            }
        }
        Write-Log "  Listenschemas exportiert: $($listIds.Count)"
    }
}

# =====================================================================================
#  HAUPTPROGRAMM
# =====================================================================================

Write-Log "Workflow-Export v$ScriptVersion gestartet"
Write-Log "Quelle: $SiteCollectionUrl"
Write-Log "Ziel  : $($script:RunFolder)"

if ($null -eq (Get-PSSnapin -Name Microsoft.SharePoint.PowerShell -ErrorAction SilentlyContinue)) {
    try {
        Add-PSSnapin Microsoft.SharePoint.PowerShell -ErrorAction Stop
    } catch {
        Write-Log "SharePoint-Snap-In nicht ladbar – Skript auf einem SharePoint-2016-Server ausführen. ($($_.Exception.Message))" 'ERROR'
        return
    }
}

try {
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor [System.Net.SecurityProtocolType]::Tls12
} catch { }
if ($IgnoreSslErrors) {
    [System.Net.ServicePointManager]::ServerCertificateValidationCallback = { $true }
}

if ($ExportNintex -and -not $NintexUseDefaultCredentials -and $null -eq $NintexCredential) {
    $NintexCredential = Get-Credential -Message 'Konto für den Nintex Workflow Web Service'
}

if ($ExportSPD2013) {
    try {
        Add-Type -AssemblyName 'Microsoft.SharePoint.WorkflowServicesBase, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c' -ErrorAction Stop
    } catch {
        Write-Log "SPD 2013: Assembly Microsoft.SharePoint.WorkflowServicesBase nicht ladbar – SPD-2013-Export deaktiviert. ($($_.Exception.Message))" 'WARN'
        $ExportSPD2013 = $false
    }
}

$site   = $null
$webIds = New-Object System.Collections.ArrayList
try {
    $site       = Get-SPSite -Identity $SiteCollectionUrl -ErrorAction Stop
    $rootWebUrl = $site.RootWeb.Url

    if ($IncludeSubWebs) {
        foreach ($w in $site.AllWebs) { [void]$webIds.Add($w.ID); $w.Dispose() }
    } else {
        [void]$webIds.Add($site.RootWeb.ID)
    }
    Write-Log "Websitesammlung: $($site.Url) – $($webIds.Count) Web(s)"

    # Global wiederverwendbare Workflows (Root-Web, _catalogs/wfpub)
    if ($ExportGloballyReusable) {
        try {
            $wfpub = $site.RootWeb.GetFolder('_catalogs/wfpub')
            if ($wfpub.Exists) {
                $n = Export-SPFolderRecursive -Folder $wfpub -TargetPath (Join-Path $script:RunFolder 'RootWeb_wfpub')
                Write-Log "Global wiederverwendbare Workflows (_catalogs/wfpub): $n Datei(en)"
            }
        } catch {
            Write-Log "_catalogs/wfpub nicht exportierbar: $($_.Exception.Message)" 'WARN'
        }
    }

    # Alle Webs
    $index = 0
    foreach ($webId in $webIds) {
        $index++
        $web = $null
        try {
            $web = $site.OpenWeb($webId)
            Export-WebWorkflows -Web $web -Index $index -Total $webIds.Count -RootWebUrl $rootWebUrl
        } catch {
            Write-Log "Web $webId fehlgeschlagen: $($_.Exception.Message)" 'ERROR'
        } finally {
            if ($null -ne $web) { $web.Dispose() }
        }
    }

    # Laufinformationen
    $farmBuild = ''
    try { $farmBuild = (Get-SPFarm).BuildVersion.ToString() } catch { }
    Save-Json -Path (Join-Path $script:RunFolder 'ExportInfo.json') -Object ([ordered]@{
        ScriptVersion     = $ScriptVersion
        ExportedAt        = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
        ExportedBy        = "$env:USERDOMAIN\$env:USERNAME"
        Server            = $env:COMPUTERNAME
        FarmBuild         = $farmBuild
        SiteCollectionUrl = $site.Url
        SiteId            = [string]$site.ID
        WebCount          = $webIds.Count
        ListsScanned      = $script:ListsScanned
        WorkflowCount     = $script:Inventory.Count
        SkippedPrevious   = $script:SkippedPrevious
        Options           = [ordered]@{
            IncludeSubWebs          = $IncludeSubWebs
            ExportNintex            = $ExportNintex
            ExportSPD2010           = $ExportSPD2010
            ExportSPD2013           = $ExportSPD2013
            ExportOotbAssociations  = $ExportOotbAssociations
            ExportGloballyReusable  = $ExportGloballyReusable
            ExportRawLibraries      = $ExportRawLibraries
            ExportListSchemas       = $ExportListSchemas
            IncludePreviousVersions = $IncludePreviousVersions
        }
    })
} catch {
    Write-Log "Abbruch: $($_.Exception.Message)" 'ERROR'
} finally {
    if ($null -ne $site) { $site.Dispose() }
}

# Inventar schreiben
$inv = @($script:Inventory)
Save-Json -Object $inv -Path (Join-Path $script:RunFolder 'Inventory.json') -Depth 4
if ($inv.Count -gt 0) {
    $inv | Select-Object * -ExcludeProperty AssociationData |
        Export-Csv -Path (Join-Path $script:RunFolder 'Inventory.csv') -NoTypeInformation -Delimiter ';' -Encoding UTF8
}

# Zusammenfassung
Write-Log '------------------------------------------------------------'
Write-Log ("Webs: {0} | Listen durchsucht: {1} | Workflows im Inventar: {2} | übersprungene Vorversionen: {3}" -f `
           $webIds.Count, $script:ListsScanned, $inv.Count, $script:SkippedPrevious)
foreach ($g in @($inv | Group-Object -Property Type | Sort-Object -Property Name)) {
    $ok  = @($g.Group | Where-Object { $_.ExportStatus -like 'OK*' }).Count
    $err = @($g.Group | Where-Object { $_.ExportStatus -eq 'FEHLER' }).Count
    $chk = @($g.Group | Where-Object { $_.ExportStatus -eq 'PRÜFEN' }).Count
    Write-Log ("  {0,-10} gesamt: {1,4} | exportiert: {2,4} | prüfen: {3,4} | Fehler: {4,4}" -f $g.Name, $g.Count, $ok, $chk, $err)
}
$failed = @($inv | Where-Object { $_.ExportStatus -eq 'FEHLER' })
if ($failed.Count -gt 0) {
    Write-Log "$($failed.Count) Workflow(s) mit Fehler – Details in Inventory.csv (Spalte Note) und Export.log." 'WARN'
}

# ZIP
if ($CreateZip) {
    try {
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zipPath = $script:RunFolder + '.zip'
        if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
        Write-Log "ZIP wird erstellt: $zipPath"
        [System.IO.Compression.ZipFile]::CreateFromDirectory($script:RunFolder, $zipPath, [System.IO.Compression.CompressionLevel]::Optimal, $false)
        Write-Host "ZIP erstellt: $zipPath" -ForegroundColor Green
    } catch {
        Write-Log "ZIP konnte nicht erstellt werden: $($_.Exception.Message)" 'ERROR'
    }
}

Write-Log 'Export abgeschlossen.' 'OK'
