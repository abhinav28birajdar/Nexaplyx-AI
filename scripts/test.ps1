$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$venv = Join-Path (Get-Location).Path '.venv/Scripts/python.exe'
$python = if (Test-Path -LiteralPath $venv) { $venv } else { 'python' }
$env:PYTHONPATH = Join-Path (Get-Location).Path '.deps'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location).Path 'build/chromium'
& $python -m pytest backend/tests -q
if ($LASTEXITCODE) { exit $LASTEXITCODE }
npm run lint
if ($LASTEXITCODE) { exit $LASTEXITCODE }
npm run build
exit $LASTEXITCODE
