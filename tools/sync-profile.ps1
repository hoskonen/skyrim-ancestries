# One-way profile sync: rebuilds a sub-profile (default CK) from the main
# profile's mod order, enabled states and plugin order, then applies the
# sub-profile's rules from profile-rules\<Profile>.txt.
#
# Preview (default) changes no files. -Apply asks before writing, backs up the
# target profile's files first and never writes to the main profile.
param(
    [string]$TargetProfile = "CK",
    [string]$MainProfile = "Ancestries",
    [switch]$Apply,
    [switch]$Yes,
    [string]$ProfilesPath = "F:\Modding\Skyrim\Ancestries\profiles",
    [string]$ModsPath = "F:\Modding\Skyrim\Ancestries\mods",
    [string]$BackupPath = "F:\Modding\Skyrim\Ancestries\profile-sync-backups",
    [string]$RulesPath
)

$ErrorActionPreference = "Stop"

$syncedFiles = @("modlist.txt", "plugins.txt", "loadorder.txt")
$pluginExtensions = @(".esp", ".esm", ".esl")

if (-not $RulesPath) {
    $RulesPath = Join-Path (Split-Path -Parent $PSScriptRoot) "profile-rules\$TargetProfile.txt"
}

$mainDir = Join-Path $ProfilesPath $MainProfile
$targetDir = Join-Path $ProfilesPath $TargetProfile

function Read-TextFile {
    param([string]$Path)
    $text = [System.IO.File]::ReadAllText($Path, (New-Object System.Text.UTF8Encoding $false))
    $newline = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
    $lines = @($text -split "\r?\n")
    if ($lines.Count -gt 0 -and $lines[-1] -eq "") {
        $lines = @($lines[0..($lines.Count - 2)])
    }
    return [pscustomobject]@{ Lines = $lines; NewLine = $newline }
}

function Get-TextContent {
    param([string[]]$Lines, [string]$NewLine)
    return (($Lines -join $NewLine) + $NewLine)
}

function Get-SeparatorInfo {
    param([string]$Name)
    if ($Name -match '^(\d+|DEV)\s+_+\s*(.*?)\s*_*separator$') {
        return [pscustomobject]@{ Kind = "main"; Name = (("$($Matches[1]) $($Matches[2])") -replace '\s+', ' ').Trim() }
    }
    if ($Name -match '^(.*)_separator$') {
        return [pscustomobject]@{ Kind = "sub"; Name = $Matches[1].Trim() }
    }
    return $null
}

function Get-ModEntries {
    # Returns modlist entries in MO2 left-pane order with their sections.
    param([string[]]$Lines)
    $entries = @()
    $body = @($Lines | Where-Object { $_ -and -not $_.StartsWith("#") })
    [array]::Reverse($body)
    $main = ""
    $sub = ""
    foreach ($line in $body) {
        $flag = $line.Substring(0, 1)
        $name = $line.Substring(1)
        if ($flag -eq "*") { continue }
        $separator = Get-SeparatorInfo $name
        if ($separator) {
            if ($separator.Kind -eq "main") { $main = $separator.Name; $sub = "" } else { $sub = $separator.Name }
        }
        $entries += [pscustomobject]@{
            Name = $name
            Enabled = ($flag -eq "+")
            IsSeparator = [bool]$separator
            Main = $main
            Sub = $sub
        }
    }
    return $entries
}

function Get-SectionLabel {
    param($Entry)
    if ($Entry.Sub) { return "$($Entry.Main) / $($Entry.Sub)" }
    return $Entry.Main
}

function Get-Rules {
    param([string]$Path)
    $rules = @()
    $lineNumber = 0
    foreach ($line in (Get-Content -LiteralPath $Path -Encoding UTF8)) {
        $lineNumber++
        $text = $line.Trim()
        if (-not $text -or $text.StartsWith("#")) { continue }

        if ($text -match '^disable:\s*(.+)$') {
            $rules += [pscustomobject]@{ Kind = "disable"; Text = $text; ModName = $Matches[1].Trim() }
            continue
        }

        if ($text -match '^disable-in:\s*([^/|]+?)\s*(?:/\s*([^|]+?)\s*)?(?:\|\s*(.+))?$') {
            $words = @()
            if ($Matches[3]) {
                $words = @($Matches[3].Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ })
            }
            $rules += [pscustomobject]@{
                Kind = "disable-in"
                Text = $text
                Main = ($Matches[1] -replace '\s+', ' ').Trim()
                Sub = if ($Matches[2]) { $Matches[2].Trim() } else { "" }
                Words = $words
            }
            continue
        }

        throw "rules file line $lineNumber is not a known rule: $text"
    }
    return $rules
}

function Test-RuleMatch {
    param($Rule, $Entry)
    if ($Entry.IsSeparator) { return $false }
    if ($Rule.Kind -eq "disable") { return $Entry.Name -ieq $Rule.ModName }
    if ($Entry.Main -ine $Rule.Main) { return $false }
    if ($Rule.Sub -and $Entry.Sub -ine $Rule.Sub) { return $false }
    if ($Rule.Words.Count -eq 0) { return $true }
    foreach ($word in $Rule.Words) {
        if ($Entry.Name -match "(?i)(?<![A-Za-z0-9])$([regex]::Escape($word))(?![A-Za-z0-9])") { return $true }
    }
    return $false
}

function Get-PluginFiles {
    param([string]$ModName)
    $dir = Join-Path $ModsPath $ModName
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { return @() }
    return @(Get-ChildItem -LiteralPath $dir -File -Force | Where-Object { $pluginExtensions -contains $_.Extension.ToLowerInvariant() })
}

function Get-PluginMasters {
    param([string]$Path)
    $stream = [System.IO.File]::OpenRead($Path)
    try {
        $reader = New-Object System.IO.BinaryReader $stream
        $type = [System.Text.Encoding]::ASCII.GetString($reader.ReadBytes(4))
        if ($type -ne "TES4") { return @() }
        $dataSize = $reader.ReadUInt32()
        [void]$reader.ReadBytes(16)
        $end = $stream.Position + $dataSize
        $masters = @()
        while ($stream.Position + 6 -le $end) {
            $subType = [System.Text.Encoding]::ASCII.GetString($reader.ReadBytes(4))
            $subSize = $reader.ReadUInt16()
            $data = $reader.ReadBytes($subSize)
            if ($subType -eq "MAST") {
                $masters += [System.Text.Encoding]::UTF8.GetString($data).TrimEnd([char]0)
            }
        }
        return $masters
    } finally {
        $stream.Dispose()
    }
}

function Write-List {
    param([string]$Title, [string[]]$Items)
    Write-Host $Title
    if (-not $Items -or $Items.Count -eq 0) {
        Write-Host "  (none)"
    } else {
        foreach ($item in $Items) { Write-Host "  $item" }
    }
    Write-Host ""
}

if ($Yes -and -not $Apply) {
    Write-Host "-Yes is only valid with -Apply."
    Write-Host "No files changed."
    exit 1
}

if ($Apply) {
    Write-Host "Profile Sync: $MainProfile -> $TargetProfile"
} else {
    Write-Host "Profile Sync Preview: $MainProfile -> $TargetProfile"
}
Write-Host ""

# --- Guards ---
$blocked = @()
$mo2Running = [bool](Get-Process -Name "ModOrganizer" -ErrorAction SilentlyContinue)

if ($TargetProfile -ieq $MainProfile) { $blocked += "target profile is the main profile" }
if (-not (Test-Path -LiteralPath $RulesPath -PathType Leaf)) { $blocked += "rules file not found: $RulesPath" }
foreach ($file in $syncedFiles) {
    if (-not (Test-Path -LiteralPath (Join-Path $mainDir $file) -PathType Leaf)) { $blocked += "main profile file missing: $MainProfile\$file" }
    if (-not (Test-Path -LiteralPath (Join-Path $targetDir $file) -PathType Leaf)) { $blocked += "target profile file missing: $TargetProfile\$file" }
}
if ($Apply -and $mo2Running) { $blocked += "Mod Organizer 2 is running; close it first so it cannot overwrite the profile files" }

if ($blocked.Count -gt 0) {
    Write-List "BLOCKED" $blocked
    Write-Host "No files changed."
    exit 1
}

if ($mo2Running) {
    Write-Host "NOTE"
    Write-Host "  Mod Organizer 2 is running. Close it before Apply."
    Write-Host ""
}

# --- Read inputs ---
$mainModlist = Read-TextFile (Join-Path $mainDir "modlist.txt")
$mainPlugins = Read-TextFile (Join-Path $mainDir "plugins.txt")
$mainLoadorder = Read-TextFile (Join-Path $mainDir "loadorder.txt")
$targetModlist = Read-TextFile (Join-Path $targetDir "modlist.txt")
try {
    $rules = @(Get-Rules $RulesPath)
} catch {
    Write-List "BLOCKED" @($_.Exception.Message)
    Write-Host "No files changed."
    exit 1
}

$mainEntries = @(Get-ModEntries $mainModlist.Lines)
$targetEntries = @(Get-ModEntries $targetModlist.Lines)

if (@($mainEntries | Where-Object { -not $_.IsSeparator }).Count -lt 50) {
    Write-List "BLOCKED" @("main profile modlist.txt looks empty or damaged")
    Write-Host "No files changed."
    exit 1
}

# Mods the target lists but main does not: fine if the folder is gone (removed
# mod or separator), suspicious if the folder still exists.
$mainNames = @{}
foreach ($entry in $mainEntries) { $mainNames[$entry.Name] = $true }
$dropped = @()
$unexpected = @()
foreach ($entry in $targetEntries) {
    if ($mainNames.ContainsKey($entry.Name)) { continue }
    if (-not $entry.IsSeparator -and (Test-Path -LiteralPath (Join-Path $ModsPath $entry.Name) -PathType Container)) {
        $unexpected += $entry.Name
    } else {
        $dropped += $entry.Name
    }
}
if ($unexpected.Count -gt 0) {
    Write-List "BLOCKED: installed mods missing from the $MainProfile modlist (open $MainProfile in MO2 once, then retry)" $unexpected
    Write-Host "No files changed."
    exit 1
}

# --- Apply rules ---
$ruleDisabled = @{}
$ruleReport = @()
$ruleProblems = @()
foreach ($rule in $rules) {
    if ($rule.Kind -eq "disable-in") {
        $sectionFound = @($mainEntries | Where-Object { $_.Main -ieq $rule.Main -and (-not $rule.Sub -or $_.Sub -ieq $rule.Sub) }).Count -gt 0
        if (-not $sectionFound) { $ruleProblems += "separator not found for rule: $($rule.Text)" }
    }
    $matched = @($mainEntries | Where-Object { Test-RuleMatch $rule $_ })
    if ($rule.Kind -eq "disable" -and $matched.Count -eq 0) { $ruleProblems += "mod not found for rule: $($rule.Text)" }
    $ruleReport += "$($rule.Text)"
    if ($matched.Count -eq 0) { $ruleReport += "    (matches no mods)" }
    foreach ($entry in $matched) {
        $ruleDisabled[$entry.Name] = $true
        $state = if ($entry.Enabled) { "enabled in $MainProfile -> disabled" } else { "already disabled in $MainProfile" }
        $ruleReport += "    $($entry.Name)  ($state)"
    }
}
if ($ruleProblems.Count -gt 0) {
    Write-List "BLOCKED: rules do not match the $MainProfile modlist" $ruleProblems
    Write-Host "No files changed."
    exit 1
}

# New modlist: main's lines in main's order, rule matches forced to disabled.
$newModlistLines = @(foreach ($line in $mainModlist.Lines) {
    if ($line.StartsWith("+") -and $ruleDisabled.ContainsKey($line.Substring(1))) { "-" + $line.Substring(1) } else { $line }
})

# Plugins from rule-disabled mods are turned off unless an enabled mod also provides them.
$enabledAfter = @{}
foreach ($entry in $mainEntries) {
    if ($entry.Enabled -and -not $entry.IsSeparator -and -not $ruleDisabled.ContainsKey($entry.Name)) { $enabledAfter[$entry.Name] = $true }
}
$providedByEnabled = @{}
$pluginPaths = @{}
foreach ($name in $enabledAfter.Keys) {
    foreach ($file in (Get-PluginFiles $name)) {
        $key = $file.Name.ToLowerInvariant()
        $providedByEnabled[$key] = $true
        if (-not $pluginPaths.ContainsKey($key)) { $pluginPaths[$key] = $file.FullName }
    }
}
$rulePlugins = @{}
foreach ($name in $ruleDisabled.Keys) {
    foreach ($file in (Get-PluginFiles $name)) {
        $key = $file.Name.ToLowerInvariant()
        if (-not $providedByEnabled.ContainsKey($key)) { $rulePlugins[$key] = $file.Name }
    }
}

$pluginsTurnedOff = @()
$newPluginLines = @(foreach ($line in $mainPlugins.Lines) {
    if ($line.StartsWith("*") -and $rulePlugins.ContainsKey($line.Substring(1).ToLowerInvariant())) {
        $pluginsTurnedOff += $line.Substring(1)
        $line.Substring(1)
    } else {
        $line
    }
})

# Warn when an active plugin needs a master that the rules turn off.
$masterWarnings = @()
if ($rulePlugins.Count -gt 0) {
    foreach ($line in $newPluginLines) {
        if (-not $line.StartsWith("*")) { continue }
        $plugin = $line.Substring(1)
        $path = $pluginPaths[$plugin.ToLowerInvariant()]
        if (-not $path) { continue }
        try {
            foreach ($master in (Get-PluginMasters $path)) {
                if ($rulePlugins.ContainsKey($master.ToLowerInvariant())) {
                    $masterWarnings += "$plugin needs $master (turned off by the rules)"
                }
            }
        } catch {
            $masterWarnings += "$plugin could not be read: $($_.Exception.Message)"
        }
    }
}

# --- Compare with the current target profile ---
$targetByName = @{}
foreach ($entry in $targetEntries) { $targetByName[$entry.Name] = $entry }
$newByName = @{}
foreach ($entry in (Get-ModEntries $newModlistLines)) { $newByName[$entry.Name] = $entry }

$added = @()
$moved = @()
$turnedOn = @()
$turnedOff = @()
foreach ($entry in (Get-ModEntries $newModlistLines)) {
    if ($entry.IsSeparator) {
        if (-not $targetByName.ContainsKey($entry.Name)) { $added += "[separator] $($entry.Name)" }
        continue
    }
    if (-not $targetByName.ContainsKey($entry.Name)) {
        $state = if ($entry.Enabled) { "enabled" } else { "disabled" }
        $added += "$($entry.Name)  ($state, $(Get-SectionLabel $entry))"
        continue
    }
    $old = $targetByName[$entry.Name]
    if ((Get-SectionLabel $old) -ine (Get-SectionLabel $entry)) {
        $moved += "$($entry.Name)  ($(Get-SectionLabel $old) -> $(Get-SectionLabel $entry))"
    }
    if ($entry.Enabled -and -not $old.Enabled) { $turnedOn += "$($entry.Name)  ($(Get-SectionLabel $entry))" }
    if (-not $entry.Enabled -and $old.Enabled) { $turnedOff += "$($entry.Name)  ($(Get-SectionLabel $entry))" }
}

$unchanged = ((Get-TextContent $newModlistLines $mainModlist.NewLine) -ceq (Get-TextContent $targetModlist.Lines $targetModlist.NewLine))

Write-List "RULES ($RulesPath)" $ruleReport
Write-List "NEW IN $TargetProfile (from $MainProfile)" $added
Write-List "MOVED TO ANOTHER SECTION" $moved
Write-List "WILL BE ENABLED IN $TargetProfile" $turnedOn
Write-List "WILL BE DISABLED IN $TargetProfile" $turnedOff
Write-List "DROPPED (no longer in $MainProfile)" $dropped
Write-List "PLUGINS TURNED OFF BY RULES" $pluginsTurnedOff
if ($masterWarnings.Count -gt 0) {
    Write-List "WARNING: MISSING MASTERS IN $TargetProfile (add these plugins' mods to the rules)" $masterWarnings
}
Write-Host "FILES"
Write-Host "  $TargetProfile\modlist.txt   <- $MainProfile order and states + rules$(if ($unchanged) { ' (already up to date)' })"
Write-Host "  $TargetProfile\plugins.txt   <- $MainProfile plugins.txt + rules"
Write-Host "  $TargetProfile\loadorder.txt <- $MainProfile loadorder.txt"
Write-Host "  Not touched: $MainProfile profile, $TargetProfile INIs, saves and other profile files."
Write-Host ""

if (-not $Apply) {
    Write-Host "No files changed."
    exit 0
}

if (-not $Yes) {
    Write-Host -NoNewline "Apply these changes to the $TargetProfile profile? [y/N]: "
    $answer = [Console]::In.ReadLine()
    if ($answer -notmatch '^(?i:y|yes)$') {
        Write-Host ""
        Write-Host "Cancelled. No files changed."
        exit 0
    }
    Write-Host ""
}

# MO2 may have been started while the prompt was open.
if (Get-Process -Name "ModOrganizer" -ErrorAction SilentlyContinue) {
    Write-List "BLOCKED" @("Mod Organizer 2 is running; close it first so it cannot overwrite the profile files")
    Write-Host "No files changed."
    exit 1
}

$contents = [ordered]@{
    "modlist.txt" = Get-TextContent $newModlistLines $mainModlist.NewLine
    "plugins.txt" = Get-TextContent $newPluginLines $mainPlugins.NewLine
    "loadorder.txt" = Get-TextContent $mainLoadorder.Lines $mainLoadorder.NewLine
}
$encoding = New-Object System.Text.UTF8Encoding $false
$backupDir = Join-Path (Join-Path $BackupPath $TargetProfile) (Get-Date -Format "yyyy-MM-dd_HH-mm-ss")
$replaced = @()

try {
    # 1. Back up the target files.
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
    foreach ($file in $syncedFiles) {
        Copy-Item -LiteralPath (Join-Path $targetDir $file) -Destination (Join-Path $backupDir $file)
        $sourceHash = (Get-FileHash -LiteralPath (Join-Path $targetDir $file)).Hash
        $backupHash = (Get-FileHash -LiteralPath (Join-Path $backupDir $file)).Hash
        if ($sourceHash -ne $backupHash) { throw "backup of $file failed verification" }
    }

    # 2. Write and verify temporary files next to the targets.
    foreach ($file in $syncedFiles) {
        $temp = Join-Path $targetDir "$file.profile-sync.tmp"
        [System.IO.File]::WriteAllText($temp, $contents[$file], $encoding)
        if ([System.IO.File]::ReadAllText($temp, $encoding) -cne $contents[$file]) { throw "temporary $file failed verification" }
    }

    # 3. Replace the target files.
    foreach ($file in $syncedFiles) {
        Move-Item -LiteralPath (Join-Path $targetDir "$file.profile-sync.tmp") -Destination (Join-Path $targetDir $file) -Force
        $replaced += $file
    }

    foreach ($file in $syncedFiles) {
        if ([System.IO.File]::ReadAllText((Join-Path $targetDir $file), $encoding) -cne $contents[$file]) { throw "$file failed verification after writing" }
    }

    Write-Host "DONE"
    Write-Host "  $TargetProfile profile updated from $MainProfile."
    Write-Host "  Backup: $backupDir"
} catch {
    Write-Host "FAILED"
    Write-Host "  Reason: $($_.Exception.Message)"
    foreach ($file in $syncedFiles) {
        $temp = Join-Path $targetDir "$file.profile-sync.tmp"
        if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp -Force -ErrorAction SilentlyContinue }
    }
    if ($replaced.Count -gt 0) {
        foreach ($file in $syncedFiles) {
            $backupFile = Join-Path $backupDir $file
            if (Test-Path -LiteralPath $backupFile) {
                Copy-Item -LiteralPath $backupFile -Destination (Join-Path $targetDir $file) -Force -ErrorAction SilentlyContinue
            }
        }
        Write-Host "  Restored the $TargetProfile files from the backup."
    } else {
        Write-Host "  The $TargetProfile files were not changed."
    }
    if (Test-Path -LiteralPath $backupDir) { Write-Host "  Backup: $backupDir" }
    exit 1
}
