$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location (Join-Path $PSScriptRoot '..')
python -m venv .venv
$python = Join-Path (Get-Location).Path '.venv/Scripts/python.exe'
& $python -m pip install -r backend/requirements.lock.txt
npm ci
& 'node_modules/.bin/install-electron.cmd'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location).Path 'build/chromium'
& $python -m playwright install chromium --only-shell
