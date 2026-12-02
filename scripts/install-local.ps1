param(
    [string]$InstallDir = "$env:LOCALAPPDATA\Programs\cosmic_byte_blitz_app"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$ResourcesDir = Join-Path $InstallDir "resources"
$TargetAsar = Join-Path $ResourcesDir "app.asar"
$BackupAsar = Join-Path $ResourcesDir "app.asar.bak"
$BuiltAsar = Join-Path $RepoRoot "build\app.asar"

if (-not (Test-Path $TargetAsar)) {
    throw "Cosmic Byte BLITZ Controller installation not found at $InstallDir"
}

$running = Get-Process | Where-Object { $_.ProcessName -match "Cosmic Byte BLITZ" }
if ($running) {
    Write-Host "Stopping running Cosmic Byte BLITZ Controller..."
    $running | Stop-Process -Force
    Start-Sleep -Seconds 1
}

if (-not (Test-Path $BackupAsar)) {
    Copy-Item $TargetAsar $BackupAsar -Force
    Write-Host "Created backup: $BackupAsar"
}

python (Join-Path $RepoRoot "scripts\pack-asar.py") $BackupAsar
if ($LASTEXITCODE -ne 0) { throw "pack-asar.py failed" }

Copy-Item $BuiltAsar $TargetAsar -Force
Write-Host "Successfully installed Cosmic Byte BLITZ Pro to $TargetAsar"
