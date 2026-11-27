$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$venv = Join-Path (Get-Location).Path '.venv/Scripts/python.exe'
$python = if (Test-Path -LiteralPath $venv) { $venv } else { 'python' }
$env:PYTHONPATH = Join-Path (Get-Location).Path '.deps'
npm run build
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $python -m PyInstaller --noconfirm --workpath build/pyinstaller --distpath build/backend-bin installer/nexaplyx-backend.spec
exit $LASTEXITCODE
