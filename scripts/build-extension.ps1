$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
New-Item -ItemType Directory -Force release | Out-Null
Compress-Archive -Path 'chrome-extension/*' -DestinationPath 'release/NexaplyxAI-Chrome.zip' -Force
