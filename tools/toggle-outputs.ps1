# Turns the generated output mods off (before running the patchers) or back on
# (to play) in the main profile. Author: hoskope
#
# Off: disables the mods in modlist.txt and removes their plugins from
#      plugins.txt and loadorder.txt, saving each plugin's position (the plugin
#      before it) to a state file.
# On:  enables the mods and puts the plugins back at the saved positions,
#      active, so MO2 does not append them at the end.
#
# Refuses while MO2 runs (it would overwrite the files), shows the changes and
# asks first, and backs up the three files.
param(
    [Parameter(Mandatory = $true)][ValidateSet("Off", "On")][string]$Mode,
    [switch]$Yes,
    [string]$Profile = "Ancestries",
    [string]$ProfilesPath = "F:\Modding\Skyrim\Ancestries\profiles",
    [string]$ModsPath = "F:\Modding\Skyrim\Ancestries\mods",
    [string]$BackupPath = "F:\Modding\Skyrim\Ancestries\profile-sync-backups"
)

$ErrorActionPreference = "Stop"

# The generated output mods, exact MO2 names.
$outputMods = @(
    "Landscape Fixer [O]",
    "TreeLODGen Output [O]",
    "PGPatcher Output [O]",
    "TexGen Output - Baseline v1",
    "DynDOLOD Output - Baseline v1"
)

$pluginExtensions = @(".esp", ".esm", ".esl")
$profileDir = Join-Path $ProfilesPath $Profile
$files = @("modlist.txt", "plugins.txt", "loadorder.txt")
$statePath = Join-Path (Join-Path $BackupPath "output-toggle") "$Profile-plugin-positions.json"
$encoding = New-Object System.Text.UTF8Encoding $false

function Read-Lines {
    param([string]$Path)
    $text = [System.IO.File]::ReadAllText($Path, $encoding)
    $newline = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
    $lines = New-Object System.Collections.ArrayList
    foreach ($line in ($text -split "\r?\n")) { [void]$lines.Add($line) }
    if ($lines.Count -gt 0 -and $lines[$lines.Count - 1] -eq "") { $lines.RemoveAt($lines.Count - 1) }
    return [pscustomobject]@{ Lines = $lines; NewLine = $newline }
}

function Get-PluginName { param([string]$Line) return $Line.TrimStart("*") }

function Stop-Blocked {
    param([string[]]$Reasons)
    Write-Host "BLOCKED"
    foreach ($reason in $Reasons) { Write-Host "  $reason" }
    Write-Host "No files changed."
    exit 1
}

Write-Host "Generated outputs $($Mode.ToUpper()) ($Profile)"
Write-Host ""

if (Get-Process -Name "ModOrganizer" -ErrorAction SilentlyContinue) {
    Stop-Blocked @("Mod Organizer 2 is running; close it first so it cannot overwrite the profile files")
}

$data = @{}
foreach ($file in $files) {
    $path = Join-Path $profileDir $file
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { Stop-Blocked @("missing $Profile\$file") }
    $data[$file] = Read-Lines $path
}

# --- Mods ---
$problems = @()
$modChanges = @()
$outputPlugins = @()
foreach ($mod in $outputMods) {
    $index = -1
    for ($i = 0; $i -lt $data["modlist.txt"].Lines.Count; $i++) {
        $line = $data["modlist.txt"].Lines[$i]
        if (($line.StartsWith("+") -or $line.StartsWith("-")) -and $line.Substring(1) -ceq $mod) { $index = $i; break }
    }
    if ($index -lt 0) { $problems += "mod not in modlist.txt: $mod"; continue }
    $want = if ($Mode -eq "On") { "+" } else { "-" }
    if ($data["modlist.txt"].Lines[$index][0] -ne $want) {
        $data["modlist.txt"].Lines[$index] = $want + $mod
        $modChanges += $mod
    }
    $dir = Join-Path $ModsPath $mod
    if (Test-Path -LiteralPath $dir -PathType Container) {
        $outputPlugins += @(Get-ChildItem -LiteralPath $dir -File | Where-Object { $pluginExtensions -contains $_.Extension.ToLowerInvariant() } | ForEach-Object { $_.Name })
    } else {
        $problems += "mod folder missing: $mod"
    }
}
if ($problems.Count -gt 0) { Stop-Blocked $problems }
$outputKeys = @{}
foreach ($name in $outputPlugins) { $outputKeys[$name.ToLowerInvariant()] = $name }

# --- Plugins ---
$pluginChanges = @()
if ($Mode -eq "Off") {
    # Save each output plugin's predecessor (skipping other output plugins) and
    # active state, then remove its lines.
    $state = @{}
    if (Test-Path -LiteralPath $statePath -PathType Leaf) {
        $saved = Get-Content -LiteralPath $statePath -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($p in $saved.PSObject.Properties) { $state[$p.Name] = $p.Value }
    }
    foreach ($file in @("plugins.txt", "loadorder.txt")) {
        $lines = $data[$file].Lines
        $previous = ""
        $keep = New-Object System.Collections.ArrayList
        $position = -1
        foreach ($line in $lines) {
            $position++
            if (-not $line -or $line.StartsWith("#")) { [void]$keep.Add($line); continue }
            $name = Get-PluginName $line
            $key = $name.ToLowerInvariant()
            if ($outputKeys.ContainsKey($key)) {
                if (-not $state.ContainsKey($key)) { $state[$key] = [pscustomobject]@{ Name = $name } }
                $entry = $state[$key]
                $entry | Add-Member -NotePropertyName "after_$($file -replace '\.txt$', '')" -NotePropertyValue $previous -Force
                $entry | Add-Member -NotePropertyName "index_$($file -replace '\.txt$', '')" -NotePropertyValue $position -Force
                if ($file -eq "plugins.txt") { $entry | Add-Member -NotePropertyName "active" -NotePropertyValue $line.StartsWith("*") -Force }
                $pluginChanges += "$file  remove $name  (after '$previous')"
                continue
            }
            $previous = $name
            [void]$keep.Add($line)
        }
        $data[$file].Lines = $keep
    }
} else {
    $state = @{}
    if (Test-Path -LiteralPath $statePath -PathType Leaf) {
        $saved = Get-Content -LiteralPath $statePath -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($p in $saved.PSObject.Properties) { $state[$p.Name] = $p.Value }
    }
    foreach ($file in @("plugins.txt", "loadorder.txt")) {
        $lines = $data[$file].Lines
        $present = @{}
        foreach ($line in $lines) { if ($line -and -not $line.StartsWith("#")) { $present[(Get-PluginName $line).ToLowerInvariant()] = $true } }
        $field = "after_$($file -replace '\.txt$', '')"
        # Insert in the saved order so output plugins that sat next to each other
        # (DynDOLOD.esp, Occlusion.esp) come back in the same order.
        $indexField = "index_$($file -replace '\.txt$', '')"
        $sorted = @($outputPlugins | Sort-Object { $k = $_.ToLowerInvariant(); if ($state.ContainsKey($k) -and $null -ne $state[$k].$indexField) { [int]$state[$k].$indexField } else { [int]::MaxValue } })
        foreach ($name in $sorted) {
            $key = $name.ToLowerInvariant()
            if ($present.ContainsKey($key)) { continue }
            $after = if ($state.ContainsKey($key)) { $state[$key].$field } else { $null }
            $active = if ($state.ContainsKey($key) -and $null -ne $state[$key].active) { [bool]$state[$key].active } else { $true }
            $text = if ($file -eq "plugins.txt" -and $active) { "*$name" } else { $name }
            $at = $lines.Count
            if ($null -ne $after) {
                if ($after -eq "") {
                    $at = 0
                    while ($at -lt $lines.Count -and ($lines[$at] -eq "" -or $lines[$at].StartsWith("#"))) { $at++ }
                } else {
                    for ($i = 0; $i -lt $lines.Count; $i++) {
                        if ($lines[$i] -and -not $lines[$i].StartsWith("#") -and (Get-PluginName $lines[$i]) -ieq $after) { $at = $i + 1; break }
                    }
                    # Skip output plugins already put back right after the same predecessor.
                    while ($at -lt $lines.Count -and $outputKeys.ContainsKey((Get-PluginName $lines[$at]).ToLowerInvariant())) { $at++ }
                }
            }
            $lines.Insert($at, $text)
            $present[$key] = $true
            $where = if ($null -eq $after) { "at the end (no saved position)" } elseif ($after -eq "") { "at the top" } else { "after '$after'" }
            $pluginChanges += "$file  add $text  $where"
        }
    }
}

Write-Host "MODS $(if ($Mode -eq 'On') { 'ENABLED' } else { 'DISABLED' })"
if ($modChanges.Count -eq 0) { Write-Host "  (none, already $($Mode.ToLower()))" } else { foreach ($m in $modChanges) { Write-Host "  $m" } }
Write-Host ""
Write-Host "PLUGINS"
if ($pluginChanges.Count -eq 0) { Write-Host "  (none)" } else { foreach ($c in $pluginChanges) { Write-Host "  $c" } }
Write-Host ""

if ($modChanges.Count -eq 0 -and $pluginChanges.Count -eq 0) {
    Write-Host "Nothing to do. No files changed."
    exit 0
}

if (-not $Yes) {
    Write-Host -NoNewline "Apply to the $Profile profile? [y/N]: "
    $answer = [Console]::In.ReadLine()
    if ($answer -notmatch '^(?i:y|yes)$') { Write-Host ""; Write-Host "Cancelled. No files changed."; exit 0 }
    Write-Host ""
}
if (Get-Process -Name "ModOrganizer" -ErrorAction SilentlyContinue) {
    Stop-Blocked @("Mod Organizer 2 is running; close it first so it cannot overwrite the profile files")
}

$backupDir = Join-Path (Join-Path (Join-Path $BackupPath "output-toggle") $Profile) (Get-Date -Format "yyyy-MM-dd_HH-mm-ss")
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
foreach ($file in $files) { Copy-Item -LiteralPath (Join-Path $profileDir $file) -Destination (Join-Path $backupDir $file) }

try {
    foreach ($file in $files) {
        $content = (($data[$file].Lines -join $data[$file].NewLine) + $data[$file].NewLine)
        $temp = Join-Path $profileDir "$file.output-toggle.tmp"
        [System.IO.File]::WriteAllText($temp, $content, $encoding)
        Move-Item -LiteralPath $temp -Destination (Join-Path $profileDir $file) -Force
    }
    if ($Mode -eq "Off") {
        $ordered = [ordered]@{}
        foreach ($key in ($state.Keys | Sort-Object)) { $ordered[$key] = $state[$key] }
        [System.IO.File]::WriteAllText($statePath, ($ordered | ConvertTo-Json -Depth 4), $encoding)
    }
} catch {
    Write-Host "FAILED"
    Write-Host "  $($_.Exception.Message)"
    foreach ($file in $files) { Copy-Item -LiteralPath (Join-Path $backupDir $file) -Destination (Join-Path $profileDir $file) -Force -ErrorAction SilentlyContinue }
    Write-Host "  Restored the files from $backupDir"
    exit 1
}

Write-Host "DONE"
Write-Host "  Backup: $backupDir"
if ($Mode -eq "Off") { Write-Host "  Plugin positions: $statePath" }
