$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$venv = Join-Path (Get-Location).Path '.venv/Scripts/python.exe'
$python = if (Test-Path -LiteralPath $venv) { $venv } else { 'python' }
$env:PYTHONPATH = Join-Path (Get-Location).Path '.deps'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location).Path 'build/chromium'
node --version
npm --version
& $python -c "import sqlite3, fastapi, keyring; from google import genai; from playwright.sync_api import sync_playwright; from pathlib import Path; print('SQLite', sqlite3.sqlite_version); print('Credential backend', type(keyring.get_keyring()).__name__); p=sync_playwright().start(); b=p.chromium.launch(); print('Chromium', b.version); b.close(); p.stop()"
exit $LASTEXITCODE
