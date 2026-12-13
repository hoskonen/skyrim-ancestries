# One-way profile sync: rebuilds a sub-profile (default CK) from the main
# profile's mod order, enabled states and plugin order, then applies the
# sub-profile's rules from profile-rules\<Profile>.txt.
#
# A rules file with "default: disabled" makes an allowlist profile (Debug):
# every mod starts off, keep/enable rules and -Test turn mods on, and the mods
# that provide missing masters are switched on automatically.
#
# Preview (default) changes no files. -Apply asks before writing, backs up the
# target profile's files first and never writes to the main profile.
param(
    [string]$TargetProfile = "CK",
    [string]$MainProfile = "Ancestries",
    [switch]$Apply,
    [switch]$Yes,
    [switch]$Full,
    # Mods to turn on for this run, comma separated; a unique part of the name
    # is enough. "none" or empty = no test mods.
    [string]$Test = "",
    # Write the three files to this folder instead of the profile (for checking
    # the result); changes no profile.
    [string]$SaveTo = "",
    [string]$ProfilesPath = "F:\Modding\Skyrim\Ancestries\profiles",
    [string]$ModsPath = "F:\Modding\Skyrim\Ancestries\mods",
    [string]$OverwritePath = "F:\Modding\Skyrim\Ancestries\overwrite",
    [string]$GameDataPath = "F:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data",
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

        if ($text -match '^default:\s*(disabled|enabled)$') {
            $rules += [pscustomobject]@{ Kind = "default"; Text = $text; Value = $Matches[1].ToLowerInvariant() }
            continue
        }

        if ($text -match '^(disable|keep|enable):\s*(.+)$') {
            $rules += [pscustomobject]@{ Kind = $Matches[1].ToLowerInvariant(); Text = $text; ModName = $Matches[2].Trim() }
            continue
        }

        if ($text -match '^(disable-in|keep-in):\s*([^/|]+?)\s*(?:/\s*([^|]+?)\s*)?(?:\|\s*(.+))?$') {
            $words = @()
            if ($Matches[4]) {
                $words = @($Matches[4].Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ })
            }
            $rules += [pscustomobject]@{
                Kind = $Matches[1].ToLowerInvariant()
                Text = $text
                Main = ($Matches[2] -replace '\s+', ' ').Trim()
                Sub = if ($Matches[3]) { $Matches[3].Trim() } else { "" }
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
    if (@("disable", "keep", "enable") -contains $Rule.Kind) { return $Entry.Name -ieq $Rule.ModName }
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
    # Long lists are cut to $Max items unless -Full is given.
    param([string]$Title, [string[]]$Items, [int]$Max = 0)
    Write-Host $Title
    if (-not $Items -or $Items.Count -eq 0) {
        Write-Host "  (none)"
    } else {
        $shown = $Items
        if ($Max -gt 0 -and -not $Full -and $Items.Count -gt $Max) { $shown = @($Items[0..($Max - 1)]) }
        foreach ($item in $shown) { Write-Host "  $item" }
        if ($shown.Count -lt $Items.Count) { Write-Host "  ... and $($Items.Count - $shown.Count) more (-Full lists all)" }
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
$mods = @($mainEntries | Where-Object { -not $_.IsSeparator })
$mainEnabled = @{}
$state = @{}
foreach ($entry in $mods) {
    $mainEnabled[$entry.Name] = $entry.Enabled
    $state[$entry.Name] = $entry.Enabled
}

function Get-StateText {
    param([string]$Name)
    $now = if ($state[$Name]) { "enabled" } else { "disabled" }
    $before = if ($mainEnabled[$Name]) { "enabled" } else { "disabled" }
    if ($now -eq $before) { return "$now, as in $MainProfile" }
    return "$before in $MainProfile -> $now"
}

$ruleReport = @()
$ruleProblems = @()
$defaultRules = @($rules | Where-Object { $_.Kind -eq "default" })
if ($defaultRules.Count -gt 1) { $ruleProblems += "more than one default: rule" }
$allowlist = ($defaultRules.Count -gt 0 -and $defaultRules[-1].Value -eq "disabled")
if ($allowlist) {
    foreach ($entry in $mods) { $state[$entry.Name] = $false }
    $ruleReport += "default: disabled"
    $ruleReport += "    every mod starts disabled ($(@($mods | Where-Object { $_.Enabled }).Count) are enabled in $MainProfile)"
}

# keep (main's state), then disable, then enable; their order in the file does not matter.
foreach ($kind in @("keep", "disable", "enable")) {
    foreach ($rule in @($rules | Where-Object { $_.Kind -eq $kind -or $_.Kind -eq "$kind-in" })) {
        $isSection = $rule.Kind.EndsWith("-in")
        if ($isSection) {
            $sectionFound = @($mainEntries | Where-Object { $_.Main -ieq $rule.Main -and (-not $rule.Sub -or $_.Sub -ieq $rule.Sub) }).Count -gt 0
            if (-not $sectionFound) { $ruleProblems += "separator not found for rule: $($rule.Text)" }
        }
        $matched = @($mods | Where-Object { Test-RuleMatch $rule $_ })
        if (-not $isSection -and $matched.Count -eq 0) { $ruleProblems += "mod not found for rule: $($rule.Text)" }
        $ruleReport += "$($rule.Text)"
        if ($matched.Count -eq 0) { $ruleReport += "    (matches no mods)" }
        foreach ($entry in $matched) {
            $state[$entry.Name] = switch ($kind) {
                "keep" { $mainEnabled[$entry.Name] }
                "disable" { $false }
                "enable" { $true }
            }
            $ruleReport += "    $($entry.Name)  ($(Get-StateText $entry.Name))"
        }
    }
}

# Test mods for this run.
$testNames = @()
foreach ($item in @($Test.Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ -and $_ -ine "none" })) {
    $found = @($mods | Where-Object { $_.Name -ieq $item })
    if ($found.Count -eq 0) {
        $found = @($mods | Where-Object { $_.Name.IndexOf($item, [StringComparison]::OrdinalIgnoreCase) -ge 0 })
    }
    if ($found.Count -eq 1) {
        $testNames += $found[0].Name
    } elseif ($found.Count -eq 0) {
        $ruleProblems += "-Test '$item' matches no mod"
    } else {
        $sample = @($found | Select-Object -First 8 | ForEach-Object { $_.Name }) -join "; "
        $ruleProblems += "-Test '$item' matches $($found.Count) mods, give more of the name: $sample"
    }
}

if ($ruleProblems.Count -gt 0) {
    Write-List "BLOCKED: rules do not match the $MainProfile modlist" $ruleProblems
    Write-Host "No files changed."
    exit 1
}

# Mods turned on that are off in main get all their plugins on; mods that keep
# main's state keep main's plugin checkboxes.
$forceAll = @{}
foreach ($name in $testNames) { $state[$name] = $true; $forceAll[$name] = $true }
foreach ($entry in $mods) {
    if ($state[$entry.Name] -and -not $mainEnabled[$entry.Name]) { $forceAll[$entry.Name] = $true }
}

# --- Plugins ---
$baseMasters = @("skyrim.esm", "update.esm", "dawnguard.esm", "hearthfires.esm", "dragonborn.esm")
# Creation Club plugins listed in Skyrim.ccc load implicitly, like the base masters.
$cccPath = Join-Path (Split-Path -Parent $GameDataPath) "Skyrim.ccc"
if (Test-Path -LiteralPath $cccPath -PathType Leaf) {
    foreach ($line in (Get-Content -LiteralPath $cccPath)) {
        $name = $line.Trim()
        if ($name -and (Test-Path -LiteralPath (Join-Path $GameDataPath $name) -PathType Leaf)) { $baseMasters += $name.ToLowerInvariant() }
    }
}
$modPlugins = @{}
$providers = @{}
$pluginNames = @{}
foreach ($entry in $mods) {
    $files = @(Get-PluginFiles $entry.Name)
    $modPlugins[$entry.Name] = $files
    foreach ($file in $files) {
        $key = $file.Name.ToLowerInvariant()
        if (-not $providers.ContainsKey($key)) { $providers[$key] = New-Object System.Collections.ArrayList }
        [void]$providers[$key].Add($entry.Name)
        $pluginNames[$key] = $file.Name
    }
}
# Plugins outside mods: game Data, then Overwrite (which wins).
$loosePaths = @{}
foreach ($dir in @($GameDataPath, $OverwritePath)) {
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { continue }
    foreach ($file in @(Get-ChildItem -LiteralPath $dir -File -Force | Where-Object { $pluginExtensions -contains $_.Extension.ToLowerInvariant() })) {
        $key = $file.Name.ToLowerInvariant()
        $loosePaths[$key] = $file.FullName
        if (-not $pluginNames.ContainsKey($key)) { $pluginNames[$key] = $file.Name }
    }
}
$mainActive = @{}
$mainListed = @{}
foreach ($line in $mainPlugins.Lines) {
    if (-not $line -or $line.StartsWith("#")) { continue }
    $name = $line.TrimStart("*")
    $key = $name.ToLowerInvariant()
    $mainListed[$key] = $name
    if (-not $pluginNames.ContainsKey($key)) { $pluginNames[$key] = $name }
    if ($line.StartsWith("*")) { $mainActive[$key] = $true }
}

$forcedPlugins = @{}
$looseOff = [ordered]@{}

function Get-ActivePlugins {
    $active = @{}
    foreach ($entry in $mods) {
        if (-not $state[$entry.Name]) { continue }
        $all = $forceAll.ContainsKey($entry.Name)
        foreach ($file in $modPlugins[$entry.Name]) {
            $key = $file.Name.ToLowerInvariant()
            if ($all -or $mainActive.ContainsKey($key) -or $forcedPlugins.ContainsKey($key)) { $active[$key] = $true }
        }
    }
    foreach ($key in @($mainActive.Keys) + @($forcedPlugins.Keys)) {
        if ($providers.ContainsKey($key) -or $looseOff.Contains($key)) { continue }
        $active[$key] = $true
    }
    return $active
}

function Get-PluginPath {
    # The winning copy: the highest-priority enabled mod, else Overwrite/Data.
    param([string]$Key)
    if ($providers.ContainsKey($Key)) {
        for ($i = $providers[$Key].Count - 1; $i -ge 0; $i--) {
            $name = $providers[$Key][$i]
            if ($state[$name]) {
                foreach ($file in $modPlugins[$name]) {
                    if ($file.Name -ieq $Key) { return $file.FullName }
                }
            }
        }
    }
    if ($loosePaths.ContainsKey($Key)) { return $loosePaths[$Key] }
    return $null
}

$mastersCache = @{}
function Get-CachedMasters {
    param([string]$Path)
    if (-not $mastersCache.ContainsKey($Path)) { $mastersCache[$Path] = @(Get-PluginMasters $Path) }
    return $mastersCache[$Path]
}

# Allowlist: switch on the mods that provide missing masters; plugins outside
# mods (Bashed Patch, Overwrite) with missing masters are turned off instead.
$autoReport = @()
if ($allowlist) {
    $rounds = 0
    do {
        $changed = $false
        $active = Get-ActivePlugins
        foreach ($key in @($active.Keys)) {
            $path = Get-PluginPath $key
            if (-not $path) { continue }
            $isLoose = -not $providers.ContainsKey($key)
            foreach ($master in (Get-CachedMasters $path)) {
                $masterKey = $master.ToLowerInvariant()
                if ($active.ContainsKey($masterKey) -or $baseMasters -contains $masterKey) { continue }
                if ($isLoose) {
                    $looseOff[$key] = "$($pluginNames[$key])  (needs $master)"
                    $changed = $true
                    break
                }
                if ($providers.ContainsKey($masterKey)) {
                    $candidates = @($providers[$masterKey])
                    $best = $candidates[-1]
                    for ($i = $candidates.Count - 1; $i -ge 0; $i--) {
                        if ($mainEnabled[$candidates[$i]]) { $best = $candidates[$i]; break }
                    }
                    if (-not $state[$best]) {
                        $state[$best] = $true
                        if (-not $mainEnabled[$best]) { $forceAll[$best] = $true }
                        $autoReport += "$best  (has $master, a master of $($pluginNames[$key]))"
                    }
                    $forcedPlugins[$masterKey] = $true
                    $active[$masterKey] = $true
                    $changed = $true
                } elseif ($loosePaths.ContainsKey($masterKey)) {
                    $forcedPlugins[$masterKey] = $true
                    $active[$masterKey] = $true
                    $changed = $true
                }
            }
        }
        $rounds++
    } while ($changed -and $rounds -lt 50)
}

$active = Get-ActivePlugins

# Every active plugin's masters must be active.
$masterWarnings = @()
foreach ($key in @($active.Keys | Sort-Object)) {
    $path = Get-PluginPath $key
    if (-not $path) { continue }
    try {
        foreach ($master in (Get-CachedMasters $path)) {
            $masterKey = $master.ToLowerInvariant()
            if (-not $active.ContainsKey($masterKey) -and $baseMasters -notcontains $masterKey) {
                $masterWarnings += "$($pluginNames[$key]) needs $master (not active)"
            }
        }
    } catch {
        $masterWarnings += "$($pluginNames[$key]) could not be read: $($_.Exception.Message)"
    }
}

$ruleDisabled = @{}
foreach ($entry in $mods) {
    if ($mainEnabled[$entry.Name] -and -not $state[$entry.Name]) { $ruleDisabled[$entry.Name] = $true }
}

# New modlist: main's lines in main's order with the new states.
$newModlistLines = @(foreach ($line in $mainModlist.Lines) {
    if (($line.StartsWith("+") -or $line.StartsWith("-")) -and $state.ContainsKey($line.Substring(1))) {
        $(if ($state[$line.Substring(1)]) { "+" } else { "-" }) + $line.Substring(1)
    } else {
        $line
    }
})

# New plugins.txt: main's order, checkboxes from the active set.
$pluginsTurnedOff = @()
$pluginsTurnedOn = @()
$newPluginLines = @(foreach ($line in $mainPlugins.Lines) {
    if (-not $line -or $line.StartsWith("#")) { $line; continue }
    $name = $line.TrimStart("*")
    $isOn = $line.StartsWith("*")
    $want = $active.ContainsKey($name.ToLowerInvariant())
    if ($isOn -and -not $want) { $pluginsTurnedOff += $name; $name }
    elseif (-not $isOn -and $want) { $pluginsTurnedOn += $name; "*" + $name }
    else { $line }
})

# Active plugins main does not list (mods off in main) go at the end, masters first.
$toAdd = @($active.Keys | Where-Object { -not $mainListed.ContainsKey($_) -and $baseMasters -notcontains $_ } | Sort-Object)
$script:addOrder = New-Object System.Collections.ArrayList
$script:addSeen = @{}
function Add-InMasterOrder {
    param([string]$Key)
    if ($script:addSeen.ContainsKey($Key)) { return }
    $script:addSeen[$Key] = $true
    $path = Get-PluginPath $Key
    if ($path) {
        foreach ($master in (Get-CachedMasters $path)) {
            $masterKey = $master.ToLowerInvariant()
            if ($toAdd -contains $masterKey) { Add-InMasterOrder $masterKey }
        }
    }
    [void]$script:addOrder.Add($Key)
}
foreach ($key in $toAdd) { Add-InMasterOrder $key }

$newLoadorderLines = @($mainLoadorder.Lines)
$loadorderListed = @{}
foreach ($line in $mainLoadorder.Lines) { if ($line -and -not $line.StartsWith("#")) { $loadorderListed[$line.ToLowerInvariant()] = $true } }
foreach ($key in $script:addOrder) {
    $name = $pluginNames[$key]
    $newPluginLines += "*$name"
    $pluginsTurnedOn += "$name  (added at the end)"
    if (-not $loadorderListed.ContainsKey($key)) { $newLoadorderLines += $name }
}

# Loose files in Overwrite load in every profile.
$overwriteNotes = @()
if ($allowlist -and (Test-Path -LiteralPath (Join-Path $OverwritePath "Scripts") -PathType Container)) {
    $pex = @(Get-ChildItem -LiteralPath (Join-Path $OverwritePath "Scripts") -Recurse -File -Filter *.pex)
    if ($pex.Count -gt 0) {
        $overwriteNotes += "Overwrite\Scripts has $($pex.Count) scripts; Overwrite loads in every profile, so they load here too:"
        foreach ($file in $pex) { $overwriteNotes += "    $($file.Name)" }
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
        $label = if ($entry.Enabled) { "enabled" } else { "disabled" }
        $added += "$($entry.Name)  ($label, $(Get-SectionLabel $entry))"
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

$listMax = if ($allowlist) { 40 } else { 0 }
Write-List "RULES ($RulesPath)" $ruleReport
if ($Test.Trim() -and $Test.Trim() -ine "none") {
    Write-List "TEST MODS (-Test)" @($testNames | ForEach-Object { "$_  ($(Get-StateText $_), all plugins on)" })
}
if ($allowlist) {
    Write-List "ENABLED FOR MISSING MASTERS" $autoReport
    Write-List "PLUGINS OUTSIDE MODS TURNED OFF (their masters are not active)" @($looseOff.Values)
}
Write-List "NEW IN $TargetProfile (from $MainProfile)" $added
Write-List "MOVED TO ANOTHER SECTION" $moved
Write-List "WILL BE ENABLED IN $TargetProfile" $turnedOn $listMax
Write-List "WILL BE DISABLED IN $TargetProfile" $turnedOff $listMax
Write-List "DROPPED (no longer in $MainProfile)" $dropped
Write-List "PLUGINS TURNED OFF (compared with $MainProfile)" $pluginsTurnedOff $listMax
Write-List "PLUGINS TURNED ON (compared with $MainProfile)" $pluginsTurnedOn
if ($masterWarnings.Count -gt 0) {
    Write-List "WARNING: MISSING MASTERS IN $TargetProfile (add these plugins' mods to the rules)" $masterWarnings
}
if ($overwriteNotes.Count -gt 0) {
    Write-List "NOTE" $overwriteNotes
}
$activeCount = @($newPluginLines | Where-Object { $_.StartsWith("*") }).Count
$enabledCount = @($state.Keys | Where-Object { $state[$_] }).Count
Write-Host "RESULT"
Write-Host "  $enabledCount mods enabled, $activeCount plugins active in plugins.txt (plus the base game masters)."
Write-Host ""
Write-Host "FILES"
Write-Host "  $TargetProfile\modlist.txt   <- $MainProfile order and states + rules$(if ($unchanged) { ' (already up to date)' })"
Write-Host "  $TargetProfile\plugins.txt   <- $MainProfile plugins.txt + rules"
Write-Host "  $TargetProfile\loadorder.txt <- $MainProfile loadorder.txt$(if ($newLoadorderLines.Count -ne $mainLoadorder.Lines.Count) { ' + added plugins' })"
Write-Host "  Not touched: $MainProfile profile, $TargetProfile INIs, saves and other profile files."
Write-Host ""

if ($SaveTo) {
    New-Item -ItemType Directory -Path $SaveTo -Force | Out-Null
    $saveEncoding = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText((Join-Path $SaveTo "modlist.txt"), (Get-TextContent $newModlistLines $mainModlist.NewLine), $saveEncoding)
    [System.IO.File]::WriteAllText((Join-Path $SaveTo "plugins.txt"), (Get-TextContent $newPluginLines $mainPlugins.NewLine), $saveEncoding)
    [System.IO.File]::WriteAllText((Join-Path $SaveTo "loadorder.txt"), (Get-TextContent $newLoadorderLines $mainLoadorder.NewLine), $saveEncoding)
    Write-Host "Saved the result to $SaveTo. No profile files changed."
    exit 0
}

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
    "loadorder.txt" = Get-TextContent $newLoadorderLines $mainLoadorder.NewLine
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
