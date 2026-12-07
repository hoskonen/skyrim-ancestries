$repo = "F:\Modding\Skyrim\ancestries-codex"

Set-Location $repo

$changes = git status --porcelain

if (-not $changes) {
    # Clean tree, but earlier commits may not have been pushed yet.
    $unpushed = @(git log "@{u}..HEAD" --oneline 2>$null)
    if ($LASTEXITCODE -ne 0 -or $unpushed.Count -eq 0) {
        Write-Host "Nothing to snapshot."
        exit 0
    }
    Write-Host "Nothing to commit, but $($unpushed.Count) commit(s) not pushed:"
    $unpushed | ForEach-Object { Write-Host "  $_" }
    Write-Host -NoNewline "Push them? [y/N]: "
    $answer = [Console]::In.ReadLine()
    if ($answer -notmatch '^(?i:y|yes)$') {
        Write-Host "Cancelled. Nothing pushed."
        exit 0
    }
    git push
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Push failed."
        exit 1
    }
    exit 0
}

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm"

$modlist = Get-Content "$repo\state\modlist.txt"
$activeModCount = @($modlist | Where-Object { $_ -match '^\+' }).Count

$profilePluginCount = @(
    Get-Content "$repo\state\plugins.txt" |
    Where-Object { $_ -match '^\*' }
).Count

# plugins.txt omits Skyrim.esm, Update.esm, DLC, and Creation Club plugins.
$builtInPluginCount = 2 + @(
    $modlist |
    Where-Object { $_ -match '^\*(?:DLC|Creation Club):' }
).Count
$pluginCount = $profilePluginCount + $builtInPluginCount

$commitMessage = "snapshot: M$activeModCount P$pluginCount - $timestamp"

Write-Host "Changes to commit and push:"
git status --short
Write-Host ""
Write-Host "Commit message: $commitMessage"
Write-Host -NoNewline "Commit all of these changes and push? [y/N]: "
$answer = [Console]::In.ReadLine()

if ($answer -notmatch '^(?i:y|yes)$') {
    Write-Host ""
    Write-Host "Cancelled. Nothing committed or pushed."
    exit 0
}

git add -A

git commit -m $commitMessage

if ($LASTEXITCODE -ne 0) {
    Write-Error "Git commit failed."
    exit 1
}

git push

if ($LASTEXITCODE -ne 0) {
    Write-Warning "Snapshot committed locally, but push failed."
    exit 1
}

Write-Host ""
Write-Host "Snapshot saved:"
Write-Host $commitMessage
