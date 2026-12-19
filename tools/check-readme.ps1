# Read-only check: compares README.md with the synchronized MO2 snapshot.
# Changes no files. Exit code 0 = no differences, 1 = differences found.
param(
    [string]$Repo = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = "Stop"

$statusModName = "Skyrim Ancestries - Testing & Issues"
$preLodSubSection = "Pre-LOD Generated Patches"
$knownTags = @(
    "SKSE", "FOMOD", "O", "SkyPatcher", "DEV", "H", "LODS", "OWLPATCH",
    "SCRIPT", "BOS", "SPID", "AUDIT", "KIDFLM", "Meshes"
)

function Get-NormalizedName {
    param([string]$Name)
    return ($Name -replace '\s*\[[^\]]*\]', '').Trim().ToLowerInvariant()
}

function Get-NormalizedHeader {
    param([string]$Name)
    return ((Get-NormalizedName $Name) -replace '&', 'and' -replace '\s+', ' ').Trim()
}

function Get-VisibleComment {
    param([string]$Value)
    $text = $Value.Trim()
    if ($text.StartsWith('"') -and $text.EndsWith('"')) {
        $text = $text.Substring(1, $text.Length - 2)
    }
    $text = $text -replace '\\n', ' ' -replace '\\"', '"'
    $text = $text -replace '(?i)\[(?:PATCH|OWLPATCH)\]', ''
    return $text.Trim()
}

function Get-NoteParagraphs {
    param([string]$Value)
    $text = $Value.Trim()
    if ($text.StartsWith('"') -and $text.EndsWith('"')) {
        $text = $text.Substring(1, $text.Length - 2)
    }
    $text = $text -replace '\\n', "`n" -replace '\\"', '"'
    $result = @()
    $found = [regex]::Matches($text, '<(?:p|pre|li)\b[^>]*>(.*?)</(?:p|pre|li)>',
        [System.Text.RegularExpressions.RegexOptions]::IgnoreCase -bor
        [System.Text.RegularExpressions.RegexOptions]::Singleline)
    foreach ($match in $found) {
        $paragraph = $match.Groups[1].Value -replace '(?i)<br\s*/?>', "`n" -replace '<[^>]+>', ''
        $paragraph = [System.Net.WebUtility]::HtmlDecode($paragraph)
        foreach ($noteLine in ($paragraph -split "`r?`n")) {
            $noteLine = ($noteLine.Trim() -replace '^-+\s*', '').Trim()
            if ($noteLine) { $result += $noteLine }
        }
    }
    if ($result.Count -eq 0 -and $text -notmatch '<[^>]+>') { $result += $text }
    return $result
}

function Get-Comparable {
    param([string]$Text)
    return ($Text -replace '\[([^\]]+)\]\([^)]+\)', '$1' -replace '[`*]', '' -replace '\s+', ' ').Trim().ToLowerInvariant()
}

$modlistLines = @(Get-Content -LiteralPath (Join-Path $Repo "state\modlist.txt") -Encoding UTF8)
$readmeLines = @(Get-Content -LiteralPath (Join-Path $Repo "README.md") -Encoding UTF8)
$issues = 0

# --- Expected structure from modlist.txt (reversed = MO2 left-pane order) ---
$leftPane = @($modlistLines | Where-Object { $_ -and -not $_.StartsWith("#") })
[array]::Reverse($leftPane)

$expected = New-Object System.Collections.Generic.List[object]
$currentMain = $null
$currentSub = $null
$listedCount = 0
$tagsSeen = @{}

foreach ($line in $leftPane) {
    $flag = $line.Substring(0, 1)
    $name = $line.Substring(1)

    foreach ($tag in [regex]::Matches($name, '\[([^\]]+)\]')) {
        $tagsSeen[$tag.Groups[1].Value] = $true
    }

    if ($flag -eq "*") {
        if ($currentMain) { $currentMain.HasContent = $true }
        continue
    }

    if ($name -match '^(\d+|DEV)\s+_+\s*(.*?)\s*_*separator$') {
        $currentMain = [pscustomobject]@{ Kind = "main"; Name = "$($Matches[1]) $($Matches[2].Trim())"; Mods = @(); HasContent = $false }
        $currentSub = $null
        $expected.Add($currentMain)
        continue
    }

    if ($name -match '^(.*)_separator$') {
        $currentSub = [pscustomobject]@{ Kind = "sub"; Name = $Matches[1].Trim(); Mods = @(); HasContent = $false; Parent = $currentMain }
        $expected.Add($currentSub)
        continue
    }

    if ($flag -ne "+" -or $name -eq $statusModName) { continue }

    $isOutput = $name -match '\[O\]'
    if ($isOutput -and -not ($currentSub -and $currentSub.Name -eq $preLodSubSection)) { continue }
    if (-not $isOutput) { $listedCount++ }

    $target = if ($currentSub) { $currentSub } else { $currentMain }
    $target.Mods += $name
    $target.HasContent = $true
    if ($currentSub -and $currentMain) { $currentMain.HasContent = $true }
}

$expectedSections = @($expected | Where-Object { $_.HasContent })

# --- Actual structure from README.md ---
$actualSections = New-Object System.Collections.Generic.List[object]
$started = $false
$current = $null

foreach ($line in $readmeLines) {
    if ($line -match '^## (.+)$') {
        $title = $Matches[1].Trim()
        if ($title -match '^(\d{3}|DEV) ') { $started = $true }
        if (-not $started) { continue }
        $current = [pscustomobject]@{ Kind = "main"; Name = $title; Mods = @() }
        $actualSections.Add($current)
        continue
    }
    if (-not $started) { continue }
    if ($line -match '<summary><strong>(.*?)</strong></summary>') {
        $current = [pscustomobject]@{ Kind = "sub"; Name = $Matches[1].Trim(); Mods = @() }
        $actualSections.Add($current)
        continue
    }
    if ($current -and $line -match '^- (.+?)(?::\s*`.*)?$') {
        $current.Mods += $Matches[1].Trim()
    }
}

Write-Host "README Check"
Write-Host ""
Write-Host "LISTED MODS"
Write-Host "  Enabled, excluding [O], separators, DLC/CC and the status mod: $listedCount"

$diaryPath = Join-Path $Repo "docs\diary.md"
$diaryHeading = @(Get-Content -LiteralPath $diaryPath -Encoding UTF8 | Where-Object { $_ -match '^# \d{4}-\d{2}-\d{2} - (\d+) listed mods' }) | Select-Object -Last 1
if ($diaryHeading -match '^# (\S+) - (\d+) listed mods') {
    $note = if ([int]$Matches[2] -eq $listedCount) { "matches" } else { "differs; add a new dated entry when documenting" }
    Write-Host "  Latest diary heading: $($Matches[1]) - $($Matches[2]) ($note)"
}
Write-Host ""

# --- Section headers ---
$expectedHeaders = @($expectedSections | ForEach-Object { "$($_.Kind): $(Get-NormalizedHeader $_.Name)" })
$actualHeaders = @($actualSections | ForEach-Object { "$($_.Kind): $(Get-NormalizedHeader $_.Name)" })

Write-Host "SECTIONS"
if ((@($expectedHeaders) -join "|") -eq (@($actualHeaders) -join "|")) {
    Write-Host "  OK ($($expectedHeaders.Count) sections)"
} else {
    $issues++
    $limit = [Math]::Max($expectedHeaders.Count, $actualHeaders.Count)
    $shown = 0
    for ($i = 0; $i -lt $limit -and $shown -lt 10; $i++) {
        $e = if ($i -lt $expectedHeaders.Count) { $expectedHeaders[$i] } else { "(none)" }
        $a = if ($i -lt $actualHeaders.Count) { $actualHeaders[$i] } else { "(none)" }
        if ($e -ne $a) {
            Write-Host "  #$($i + 1) MO2: $e"
            Write-Host "  #$($i + 1) README: $a"
            $shown++
        }
    }
    Write-Host "  (first differences shown; later sections may only be shifted)"
}
Write-Host ""

# --- Mods: membership, placement, order ---
$expectedPlacement = @{}
$expectedOrder = @()
foreach ($section in $expectedSections) {
    foreach ($mod in $section.Mods) {
        $key = Get-NormalizedName $mod
        $expectedPlacement[$key] = "$($section.Kind): $($section.Name)"
        $expectedOrder += $key
    }
}

$actualPlacement = @{}
$actualOrder = @()
foreach ($section in $actualSections) {
    if ($section.Kind -eq "main" -and $section.Name -match '^00[12] ') { continue }
    foreach ($mod in $section.Mods) {
        $key = Get-NormalizedName $mod
        $actualPlacement[$key] = "$($section.Kind): $($section.Name)"
        $actualOrder += $key
    }
}

$missing = @($expectedOrder | Where-Object { -not $actualPlacement.ContainsKey($_) })
$extra = @($actualOrder | Where-Object { -not $expectedPlacement.ContainsKey($_) })

Write-Host "MODS"
if ($missing.Count -eq 0 -and $extra.Count -eq 0) {
    Write-Host "  OK: README lists exactly the enabled mods"
} else {
    $issues++
    foreach ($m in $missing) { Write-Host "  Missing from README: $m ($($expectedPlacement[$m]))" }
    foreach ($m in $extra) { Write-Host "  Not enabled in MO2: $m ($($actualPlacement[$m]))" }
}

$misplaced = @($expectedOrder | Where-Object {
    $actualPlacement.ContainsKey($_) -and
    (Get-NormalizedHeader $actualPlacement[$_]) -ne (Get-NormalizedHeader $expectedPlacement[$_])
})
if ($misplaced.Count -gt 0) {
    $issues++
    foreach ($m in $misplaced) {
        Write-Host "  Wrong section: $m"
        Write-Host "    MO2: $($expectedPlacement[$m])  README: $($actualPlacement[$m])"
    }
}

$commonExpected = @($expectedOrder | Where-Object { $actualPlacement.ContainsKey($_) })
$commonActual = @($actualOrder | Where-Object { $expectedPlacement.ContainsKey($_) })
$firstOrderDiff = -1
for ($i = 0; $i -lt [Math]::Min($commonExpected.Count, $commonActual.Count); $i++) {
    if ($commonExpected[$i] -ne $commonActual[$i]) { $firstOrderDiff = $i; break }
}
if ($firstOrderDiff -ge 0) {
    $issues++
    Write-Host "  Order differs from MO2 left pane starting at:"
    Write-Host "    MO2: $($commonExpected[$firstOrderDiff])"
    Write-Host "    README: $($commonActual[$firstOrderDiff])"
} elseif ($missing.Count -eq 0 -and $extra.Count -eq 0 -and $misplaced.Count -eq 0) {
    Write-Host "  OK: order and sections match the MO2 left pane"
}
Write-Host ""

# --- Comments and notes ---
$readmeComparable = Get-Comparable ($readmeLines -join " ")
$commentsPath = Join-Path $Repo "state\comments-notes.md"
$enabledNames = @{}
foreach ($line in $modlistLines) { if ($line.StartsWith("+")) { $enabledNames[$line.Substring(1)] = $true } }

$missingMetadata = @()
$currentMod = $null
foreach ($line in (Get-Content -LiteralPath $commentsPath -Encoding UTF8)) {
    if ($line -match '^## (.+)$') { $currentMod = $Matches[1].Trim(); continue }
    if (-not $currentMod -or $currentMod -eq $statusModName -or -not $enabledNames.ContainsKey($currentMod)) { continue }
    if ($currentMod -match '\[O\]') { continue }

    if ($line -match '^- Comments: (.*)$') {
        $text = Get-VisibleComment $Matches[1]
        if ($text -and -not $readmeComparable.Contains((Get-Comparable $text))) {
            $missingMetadata += "  Comment missing or changed: $currentMod -> $text"
        }
    } elseif ($line -match '^- Notes: (.*)$') {
        foreach ($paragraph in (Get-NoteParagraphs $Matches[1])) {
            if (-not $readmeComparable.Contains((Get-Comparable $paragraph))) {
                $missingMetadata += "  Note missing or changed: $currentMod -> $paragraph"
            }
        }
    }
}

Write-Host "COMMENTS AND NOTES"
if ($missingMetadata.Count -eq 0) {
    Write-Host "  OK"
} else {
    $issues++
    $missingMetadata | ForEach-Object { Write-Host $_ }
}
Write-Host ""

# --- Metadata tags ---
$unknownTags = @($tagsSeen.Keys | Where-Object { $knownTags -notcontains $_ } | Sort-Object)
Write-Host "TAGS"
if ($unknownTags.Count -eq 0) {
    Write-Host "  OK"
} else {
    Write-Host "  Not documented in AGENTS.md: $($unknownTags -join ', ')"
}
Write-Host ""

if ($issues -eq 0) {
    Write-Host "README matches the synchronized MO2 snapshot."
    exit 0
}

Write-Host "README differs from the synchronized MO2 snapshot."
exit 1
