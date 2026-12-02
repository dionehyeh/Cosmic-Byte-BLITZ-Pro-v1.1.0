param(
    [string]$Version = "1.2.0",
    [string]$StockInstallDir = "$env:LOCALAPPDATA\Programs\cosmic_byte_blitz_app"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$ReleaseRoot = Join-Path $RepoRoot "release"
$AppOutDir = Join-Path $ReleaseRoot "CosmicByteBlitzPro-v$Version-win32"
$ExeOut = Join-Path $ReleaseRoot "CosmicByteBlitzPro-v$Version-win32.exe"
$ZipOut = Join-Path $ReleaseRoot "CosmicByteBlitzPro-v$Version-win32.zip"

if (-not (Test-Path $StockInstallDir)) {
    throw "Stock Electron runtime not found at $StockInstallDir"
}

$BackupAsar = Join-Path $StockInstallDir "resources\app.asar.bak"
$BaseAsar = if (Test-Path $BackupAsar) { $BackupAsar } else { Join-Path $StockInstallDir "resources\app.asar" }

python (Join-Path $RepoRoot "scripts\pack-asar.py") $BaseAsar
if ($LASTEXITCODE -ne 0) { throw "pack-asar.py failed" }

if (Test-Path $AppOutDir) { Remove-Item $AppOutDir -Recurse -Force }
New-Item -ItemType Directory -Force -Path $AppOutDir | Out-Null

# Copy Electron runtime excluding uninstaller & updater junk
Get-ChildItem $StockInstallDir | Where-Object {
    $_.Name -notmatch "^Uninstall " -and $_.Name -ne "resources"
} | ForEach-Object {
    Copy-Item $_.FullName (Join-Path $AppOutDir $_.Name) -Recurse -Force
}

$OutRes = Join-Path $AppOutDir "resources"
New-Item -ItemType Directory -Force -Path $OutRes | Out-Null
Get-ChildItem (Join-Path $StockInstallDir "resources") | Where-Object {
    $_.Name -notmatch "^app\.asar(\.bak)?$"
} | ForEach-Object {
    Copy-Item $_.FullName (Join-Path $OutRes $_.Name) -Recurse -Force
}

Copy-Item (Join-Path $RepoRoot "build\app.asar") (Join-Path $OutRes "app.asar") -Force
Copy-Item (Join-Path $RepoRoot "README.md") (Join-Path $AppOutDir "README.md") -Force
Copy-Item (Join-Path $RepoRoot "LICENSE") (Join-Path $AppOutDir "LICENSE.txt") -Force

if (Test-Path $ExeOut) { Remove-Item $ExeOut -Force }
if (Test-Path $ZipOut) { Remove-Item $ZipOut -Force }

$sevenZ = Get-Command "7z.exe" -ErrorAction SilentlyContinue
if ($sevenZ) {
    $sfx = Join-Path (Split-Path (Split-Path $sevenZ.Source)) "apps\7zip\current\7z.sfx"
    if (-not (Test-Path $sfx)) {
        $sfx = Get-ChildItem "$env:USERPROFILE\scoop\apps\7zip" -Recurse -Filter "7z.sfx" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
    }
    Push-Location $ReleaseRoot
    if ($sfx -and (Test-Path $sfx)) {
        & $sevenZ.Source a -t7z -mx=7 "-sfx$sfx" $ExeOut (Split-Path -Leaf $AppOutDir) | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "7z SFX build failed" }
        Write-Host "Built standalone release EXE: $ExeOut"
    }
    & $sevenZ.Source a -tzip -mx=7 $ZipOut (Split-Path -Leaf $AppOutDir) | Out-Null
    Pop-Location
}

Write-Host "Portable folder ready: $AppOutDir"
