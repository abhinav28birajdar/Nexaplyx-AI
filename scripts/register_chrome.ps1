$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$manifestPath = Join-Path (Get-Location) 'build/chrome-native-host.json'
$backendPath = Join-Path (Get-Location) 'build/backend-bin/nexaplyx-backend/nexaplyx-backend.exe'
if (-not (Test-Path -LiteralPath $backendPath -PathType Leaf)) { throw 'Run scripts/build.ps1 first.' }
$manifest = Get-Content -Raw -LiteralPath 'installer/chrome-native-host.json' | ConvertFrom-Json
$manifest.path = $backendPath
$manifest | ConvertTo-Json | Set-Content -Encoding utf8NoBOM -LiteralPath $manifestPath
$registryPath = 'HKCU:\Software\Google\Chrome\NativeMessagingHosts\com.nexaplyx.agent'
if (Test-Path -LiteralPath $registryPath) {
    $existing = (Get-Item -LiteralPath $registryPath).GetValue('')
    if ($existing -ne $manifestPath) { throw 'Chrome is already registered to a different NEXAPLYX host. Use the installed app.' }
}
New-Item -Path $registryPath -Force | Out-Null
Set-Item -LiteralPath $registryPath -Value $manifestPath
Write-Output "Registered Chrome native host: $manifestPath"
