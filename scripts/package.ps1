$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$chrome = Get-ChildItem -Path 'build/chromium/chromium_headless_shell-*/chrome-headless-shell-win64/chrome-headless-shell.exe' -ErrorAction SilentlyContinue
if (-not $chrome) { throw 'Chromium is missing. Run scripts/setup.ps1 first.' }
& (Join-Path $PSScriptRoot 'build.ps1')
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$env:ELECTRON_BUILDER_CACHE = Join-Path (Get-Location).Path 'build/electron-cache'
$env:CSC_IDENTITY_AUTO_DISCOVERY = 'false'
if (-not $env:ELECTRON_BUILDER_COMPRESSION_LEVEL) { $env:ELECTRON_BUILDER_COMPRESSION_LEVEL = '1' }
& 'node_modules/.bin/electron-builder.cmd' --win nsis --x64 --config.win.signAndEditExecutable=false --config.nsis.differentialPackage=false --publish never
exit $LASTEXITCODE
