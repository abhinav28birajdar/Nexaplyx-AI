$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$venv = Join-Path (Get-Location).Path '.venv/Scripts/python.exe'
if (Test-Path -LiteralPath $venv) { $env:NEXAPLYX_PYTHON = $venv }
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location).Path 'build/chromium'
npm run dev:desktop
exit $LASTEXITCODE
