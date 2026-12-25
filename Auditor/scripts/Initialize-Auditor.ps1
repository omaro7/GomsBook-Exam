$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (!(Test-Path '.env')) {
    @('WEB_PORT=18080', "MYSQL_PASSWORD=$([guid]::NewGuid().ToString('N'))", "MYSQL_ROOT_PASSWORD=$([guid]::NewGuid().ToString('N'))") | Set-Content -Encoding ascii '.env'
    Write-Host '[OK] .env created with random passwords.'
} else { Write-Host '[OK] Existing .env preserved.' }
docker compose -p gomsbook-auditor config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Compose configuration check failed.' }
