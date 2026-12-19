# Record CPU samples of the running game, then list the CPU time per SKSE plugin.
# Run it yourself from an administrator PowerShell while playing, at the spot with low FPS:
#   powershell -ExecutionPolicy Bypass -File tools\fps\fps_profile.ps1 -Name whiterun
# It only records; it changes nothing in the game, MO2 or Windows settings.
param(
    [string]$Name = "capture",
    [ValidateRange(5, 120)][int]$Seconds = 30,
    [int]$Delay = 10
)

$ErrorActionPreference = "Stop"
$wpr = "$env:SystemRoot\System32\wpr.exe"
$recProfile = Join-Path $PSScriptRoot "sampling.wprp"
$out = "F:\ClaudeTemp\skse_fps"

$me = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Recording needs an administrator PowerShell."
}
if (-not (Get-Process SkyrimSE -ErrorAction SilentlyContinue)) { throw "SkyrimSE.exe is not running." }
if ($Name -notmatch '^[\w-]+$') { throw "Use only letters, digits, _ and - in -Name." }

New-Item -ItemType Directory -Force $out | Out-Null
$etl = Join-Path $out ("{0}-{1}.etl" -f $Name, (Get-Date -Format "yyyyMMdd-HHmmss"))

Write-Host "Switch to the game now. Recording starts in $Delay s and runs for $Seconds s."
Start-Sleep -Seconds $Delay
& $wpr -start "${recProfile}!Sampling.Verbose" -filemode -recordtempto $out
if ($LASTEXITCODE -ne 0) { throw "wpr could not start (is another recording running? wpr -status)." }
$saved = $false
try {
    Start-Sleep -Seconds $Seconds
    & $wpr -stop $etl
    $saved = ($LASTEXITCODE -eq 0)
} finally {
    if (-not $saved) { & $wpr -cancel }
}
if (-not $saved) { throw "wpr could not save the recording." }
[Console]::Beep()
python (Join-Path $PSScriptRoot "fps_report.py") $etl
