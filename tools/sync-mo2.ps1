param(
    [string]$Repo = "F:\Modding\Skyrim\ancestries-codex"
)

# Stop on any failed copy or write so stale state is never reported as synchronized.
$ErrorActionPreference = "Stop"

$mo2Profile = "F:\Modding\Skyrim\Ancestries\profiles\Ancestries"
$mo2Mods = "F:\Modding\Skyrim\Ancestries\mods"
$repo = $Repo

Copy-Item `
    "$mo2Profile\modlist.txt" `
    "$repo\state\modlist.txt" `
    -Force

Copy-Item `
    "$mo2Profile\plugins.txt" `
    "$repo\state\plugins.txt" `
    -Force

Copy-Item `
    "$mo2Profile\loadorder.txt" `
    "$repo\state\loadorder.txt" `
    -Force

$metadata = @("# MO2 Comments and Notes", "")
$commentsByMod = @{}
$notesByMod = @{}

Get-Content "$repo\state\modlist.txt" | ForEach-Object {
    if (-not $_.StartsWith("+")) {
        return
    }

    $modName = $_.Substring(1)
    $metaPath = Join-Path (Join-Path $mo2Mods $modName) "meta.ini"

    if (-not (Test-Path -LiteralPath $metaPath)) {
        return
    }

    $comments = ""
    $notes = ""

    Get-Content -LiteralPath $metaPath -Encoding UTF8 | ForEach-Object {
        if ($_ -match "^comments=(.*)$") {
            $comments = $Matches[1].Trim()
        } elseif ($_ -match "^notes=(.*)$") {
            $notes = $Matches[1].Trim()
        }
    }

    if ($comments -or $notes) {
        $metadata += "## $modName"

        if ($comments) {
            $commentsByMod[$modName] = $comments

            $metadata += ""
            $metadata += "- Comments: $comments"
        }

        if ($notes) {
            $notesByMod[$modName] = $notes

            $metadata += ""
            $metadata += "- Notes: $notes"
        }

        $metadata += ""
    }
}

$metadata | Set-Content "$repo\state\comments-notes.md" -Encoding UTF8

function Get-ReadmeModName {
    param([string]$ModName)

    return ($ModName -replace '\s+\[(?:SKSE|FOMOD|O|OWLPATCH)\]', '').Trim()
}

function Get-InlineCode {
    param([string]$Value)

    $text = Get-VisibleComment $Value

    if (-not $text) {
        return ""
    }

    $text = $text -replace '`', '``'

    return "``$text``"
}

function Get-VisibleComment {
    param([string]$Value)

    $text = $Value.Trim()

    if ($text.StartsWith('"') -and $text.EndsWith('"')) {
        $text = $text.Substring(1, $text.Length - 2)
    }

    $text = $text -replace '\\n', ' '
    $text = $text -replace '\\"', '"'
    $text = $text -replace '(?i)\[(?:PATCH|OWLPATCH)\]', ''

    return $text.Trim()
}

function Get-TopListItem {
    param([string]$ModName)

    $displayName = Get-ReadmeModName $ModName

    if ($commentsByMod.ContainsKey($ModName)) {
        $comment = Get-InlineCode $commentsByMod[$ModName]

        if ($comment) {
            return "- $displayName`: $comment"
        }
    }

    return "- $displayName"
}

function Get-PlainNoteParagraphs {
    param([string]$Value)

    $text = $Value.Trim()

    if ($text.StartsWith('"') -and $text.EndsWith('"')) {
        $text = $text.Substring(1, $text.Length - 2)
    }

    $text = $text `
        -replace '\\n', "`n" `
        -replace '\\"', '"'

    $paragraphs = @()
    $matches = [regex]::Matches(
        $text,
        '<(?:p|pre|li)\b[^>]*>(.*?)</(?:p|pre|li)>',
        [System.Text.RegularExpressions.RegexOptions]::IgnoreCase -bor
            [System.Text.RegularExpressions.RegexOptions]::Singleline
    )

    foreach ($match in $matches) {
        $paragraph = $match.Groups[1].Value `
            -replace '(?i)<br\s*/?>', "`n" `
            -replace '<[^>]+>', ''
        $paragraph = [System.Net.WebUtility]::HtmlDecode($paragraph).Trim()

        if ($paragraph) {
            $paragraphs += $paragraph
        }
    }

    if ($paragraphs.Count -eq 0 -and $text -notmatch '<[^>]+>') {
        $paragraphs += $text
    }

    return $paragraphs
}

function Get-StatusListItem {
    param([string]$Item)

    if ($Item.StartsWith("`t")) {
        return "  - $($Item.Substring(1))"
    }

    return "- $Item"
}

$enabledMods = @()

Get-Content "$repo\state\modlist.txt" | ForEach-Object {
    if ($_.StartsWith("+")) {
        $enabledMods += $_.Substring(1)
    }
}

# modlist.txt is highest priority first; reverse to MO2 left-pane order.
[array]::Reverse($enabledMods)

$developingMods = @($enabledMods | Where-Object {
    $_ -match '\[DEV\]' -and $_ -notmatch '\[O\]'
})
$patchMods = @($enabledMods | Where-Object {
    $_ -notmatch '\[O\]' -and
    $commentsByMod.ContainsKey($_) -and
    $commentsByMod[$_] -match '(?i)\[PATCH\]'
})
$owlPatchMods = @($enabledMods | Where-Object {
    $_ -notmatch '\[O\]' -and (
        $_ -match '(?i)\[OWLPATCH\]' -or
        ($commentsByMod.ContainsKey($_) -and
            $commentsByMod[$_] -match '(?i)\[OWLPATCH\]')
    )
})

$statusModName = "Skyrim Ancestries - Testing & Issues"
$statusMetaPath = Join-Path (Join-Path $mo2Mods $statusModName) "meta.ini"
$statusCategories = @("[CRITICAL]", "[TEST]", "[BROKEN]", "[TODO]", "[NOTE]")
$status = [ordered]@{}

$statusCategories | ForEach-Object {
    $status[$_] = @()
}

if (Test-Path -LiteralPath $statusMetaPath) {
    $rawNotes = ""

    Get-Content -LiteralPath $statusMetaPath -Encoding UTF8 | ForEach-Object {
        if ($_ -match "^notes=(.*)$") {
            $rawNotes = $Matches[1].Trim()
        }
    }

    if ($rawNotes.StartsWith('"') -and $rawNotes.EndsWith('"')) {
        $rawNotes = $rawNotes.Substring(1, $rawNotes.Length - 2)
    }

    $html = $rawNotes `
        -replace '\\n', "`n" `
        -replace '\\"', '"'

    $paragraphs = @()
    $matches = [regex]::Matches(
        $html,
        '<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>',
        [System.Text.RegularExpressions.RegexOptions]::IgnoreCase -bor
            [System.Text.RegularExpressions.RegexOptions]::Singleline
    )

    foreach ($match in $matches) {
        $text = $match.Groups[1].Value `
            -replace '(?i)<br\s*/?>', "`n" `
            -replace '<[^>]+>', ''
        $text = [System.Net.WebUtility]::HtmlDecode($text)

        foreach ($line in ($text -split "`r?`n")) {
            $line = $line.Trim()

            if ($line) {
                $paragraphs += $line
            }
        }
    }

    $currentCategory = $null

    foreach ($paragraph in $paragraphs) {
        if ($statusCategories -contains $paragraph) {
            $currentCategory = $paragraph
            continue
        }

        if ($paragraph -match '^(\[(?:CRITICAL|TEST|BROKEN|TODO|NOTE)\])\s*(.*)$') {
            $currentCategory = $Matches[1]
            $item = $Matches[2].Trim() -replace '^-+\s*', ''

            if ($item) {
                $status[$currentCategory] += $item
            }

            continue
        }

        if ($currentCategory) {
            # A "-item" line following another entry is kept as its sub-item.
            if ($paragraph -match '^-+\s*(.*)$' -and $status[$currentCategory].Count -gt 0) {
                $status[$currentCategory] += "`t$($Matches[1].Trim())"
            } else {
                $status[$currentCategory] += ($paragraph -replace '^-+\s*', '')
            }
        }
    }
}

$hasStatus = $false

foreach ($category in $statusCategories) {
    if ($status[$category].Count -gt 0) {
        $hasStatus = $true
        break
    }
}

$statusOutput = @("# Skyrim Ancestries - Testing & Issues", "")

if ($hasStatus) {
    foreach ($category in $statusCategories) {
        if ($status[$category].Count -eq 0) {
            continue
        }

        $statusOutput += "## $category"
        $statusOutput += ""

        foreach ($item in $status[$category]) {
            $statusOutput += Get-StatusListItem $item
        }

        $statusOutput += ""
    }
} else {
    $statusOutput += "No active project status entries."
    $statusOutput += ""
}

$statusOutput | Set-Content "$repo\state\project-status.md" -Encoding UTF8

$readmePath = "$repo\README.md"
$readme = Get-Content -LiteralPath $readmePath -Encoding UTF8

$overviewReadme = @(
    "<!-- mod-development:start -->",
    "## Being Developed",
    ""
)

if ($developingMods.Count -gt 0) {
    foreach ($modName in $developingMods) {
        $overviewReadme += Get-TopListItem $modName
    }
} else {
    $overviewReadme += "- None"
}

$overviewReadme += ""
$overviewReadme += "## Patches Created"
$overviewReadme += ""

if ($patchMods.Count -gt 0) {
    foreach ($modName in $patchMods) {
        $overviewReadme += Get-TopListItem $modName
    }
} else {
    $overviewReadme += "- None"
}

$overviewReadme += ""
$overviewReadme += "## Open World Loot Patches"
$overviewReadme += ""

if ($owlPatchMods.Count -gt 0) {
    foreach ($modName in $owlPatchMods) {
        $overviewReadme += "- $(Get-ReadmeModName $modName)"

        if ($commentsByMod.ContainsKey($modName)) {
            $comment = Get-InlineCode $commentsByMod[$modName]

            if ($comment) {
                $overviewReadme += "  - $comment"
            }
        }

        if ($notesByMod.ContainsKey($modName)) {
            foreach ($paragraph in (Get-PlainNoteParagraphs $notesByMod[$modName])) {
                $overviewReadme += "  - $(Get-InlineCode $paragraph)"
            }
        }
    }
} else {
    $overviewReadme += "- None"
}

$overviewReadme += ""
$overviewReadme += "<!-- mod-development:end -->"

$overviewStart = [Array]::IndexOf($readme, "<!-- mod-development:start -->")
$overviewEnd = [Array]::IndexOf($readme, "<!-- mod-development:end -->")

if ($overviewStart -ge 0 -and $overviewEnd -ge $overviewStart) {
    $before = @()
    $after = @()

    if ($overviewStart -gt 0) {
        $before = @($readme[0..($overviewStart - 1)])
    }

    if ($overviewEnd -lt ($readme.Count - 1)) {
        $after = @($readme[($overviewEnd + 1)..($readme.Count - 1)])
    }

    $readme = $before + $overviewReadme + $after
} else {
    $metricStart = [Array]::IndexOf($readme, "| Metric | Value |")
    $metricEnd = $metricStart

    if ($metricStart -ge 0) {
        while ($metricEnd -lt $readme.Count -and $readme[$metricEnd].Trim()) {
            $metricEnd++
        }

        $before = @()
        $after = @()

        if ($metricStart -gt 0) {
            $before = @($readme[0..($metricStart - 1)])
        }

        if ($metricEnd -lt ($readme.Count - 1)) {
            $after = @($readme[($metricEnd + 1)..($readme.Count - 1)])
        }

        $readme = $before + $overviewReadme + "" + $after
    }
}

# "To Be Tested": one line per test in docs/testing.md ("## Place", "### Test",
# "- Status:", "- Waiting for:"), followed by the MO2 notes under [TEST].
$testingReadme = @(
    "<!-- testing:start -->",
    "## To Be Tested",
    ""
)
$testingPath = "$repo\docs\testing.md"
$tests = @()

if (Test-Path -LiteralPath $testingPath) {
    $place = ""
    $test = $null
    $slugCounts = @{}

    foreach ($line in (Get-Content -LiteralPath $testingPath -Encoding UTF8)) {
        if ($line -match '^(#{1,6})\s+(.+?)\s*$') {
            $level = $Matches[1].Length
            $heading = $Matches[2]

            # Same anchor as GitHub and VS Code: repeated headings get -1, -2...
            $slug = ($heading.ToLowerInvariant() -replace '[^\p{L}\p{N}_\- ]', '') -replace ' ', '-'

            if ($slugCounts.ContainsKey($slug)) {
                $slugCounts[$slug]++
                $slug = "$slug-$($slugCounts[$slug])"
            } else {
                $slugCounts[$slug] = 0
            }

            $test = $null

            if ($level -eq 2) {
                $place = $heading
            } elseif ($level -eq 3) {
                $test = @{ Place = $place; Title = $heading; Slug = $slug; Status = ""; Waiting = "" }
                $tests += $test
            }
        } elseif ($test -and $line -match '^- Status:\s*(.+?)\s*$') {
            $test.Status = $Matches[1]
        } elseif ($test -and $line -match '^- Waiting for:\s*(.+?)\s*$') {
            $test.Waiting = $Matches[1]
        }
    }
}

if ($tests.Count -gt 0) {
    $testingReadme += "Steps and expected results: [docs/testing.md](docs/testing.md)."
    $testingReadme += ""

    foreach ($test in $tests) {
        $item = "- $($test.Place): [$($test.Title)](docs/testing.md#$($test.Slug))"

        if ($test.Status -and $test.Status -ne "Open") {
            $item += " - **$($test.Status)**"
        }

        if ($test.Waiting) {
            $item += " - waiting for: $($test.Waiting)"
        }

        $testingReadme += $item
    }

    $testingReadme += ""
}

if ($status["[TEST]"].Count -gt 0) {
    $testingReadme += "### From the MO2 notes"
    $testingReadme += ""

    foreach ($item in $status["[TEST]"]) {
        $testingReadme += Get-StatusListItem $item
    }

    $testingReadme += ""
} elseif ($tests.Count -eq 0) {
    $testingReadme += "Nothing to test."
    $testingReadme += ""
}

$testingReadme += "<!-- testing:end -->"

$start = [Array]::IndexOf($readme, "<!-- testing:start -->")
$end = [Array]::IndexOf($readme, "<!-- testing:end -->")

if ($start -ge 0 -and $end -ge $start) {
    $after = @()

    if ($end -lt ($readme.Count - 1)) {
        $after = @($readme[($end + 1)..($readme.Count - 1)])
    }
} else {
    # First run: put the block above the mod-development block.
    $start = [Array]::IndexOf($readme, "<!-- mod-development:start -->")

    if ($start -lt 0) {
        $start = [Math]::Min(6, $readme.Count)
    }

    $after = @("")

    if ($start -lt $readme.Count) {
        $after += @($readme[$start..($readme.Count - 1)])
    }
}

$before = @()

if ($start -gt 0) {
    $before = @($readme[0..($start - 1)])
}

$readme = $before + $testingReadme + $after

# [TEST] notes are listed in the testing block above.
$statusReadmeCategories = @($statusCategories | Where-Object {
    $_ -ne "[TEST]" -and $status[$_].Count -gt 0
})

$statusReadme = @(
    "<!-- project-status:start -->",
    "## Project Status",
    ""
)
$statusNames = @{
    "[CRITICAL]" = "Critical"
    "[BROKEN]" = "Broken"
    "[TODO]" = "Todo"
    "[NOTE]" = "Notes"
}

if ($statusReadmeCategories.Count -gt 0) {
    foreach ($category in $statusReadmeCategories) {
        $statusReadme += "### $($statusNames[$category])"
        $statusReadme += ""

        foreach ($item in $status[$category]) {
            $statusReadme += Get-StatusListItem $item
        }

        $statusReadme += ""
    }
} else {
    $statusReadme += "No active project status entries."
    $statusReadme += ""
}

$statusReadme += "<!-- project-status:end -->"

$start = [Array]::IndexOf($readme, "<!-- project-status:start -->")
$end = [Array]::IndexOf($readme, "<!-- project-status:end -->")

if ($start -ge 0 -and $end -ge $start) {
    $before = @()
    $after = @()

    if ($start -gt 0) {
        $before = @($readme[0..($start - 1)])
    }

    if ($end -lt ($readme.Count - 1)) {
        $after = @($readme[($end + 1)..($readme.Count - 1)])
    }

    $readme = $before + $statusReadme + $after
} else {
    $insertAt = [Array]::IndexOf($readme, "| Metric | Value |")

    if ($insertAt -lt 0) {
        $insertAt = 4
    }

    $before = @()
    $after = @()

    if ($insertAt -gt 0) {
        $before = @($readme[0..($insertAt - 1)])
    }

    if ($insertAt -le ($readme.Count - 1)) {
        $after = @($readme[$insertAt..($readme.Count - 1)])
    }

    $readme = $before + $statusReadme + "" + $after
}

$readme | Set-Content $readmePath -Encoding UTF8

Write-Host "MO2 state synchronized."
