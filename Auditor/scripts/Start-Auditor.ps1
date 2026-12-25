$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
& "$PSScriptRoot\Initialize-Auditor.ps1"
docker compose -p gomsbook-auditor up -d --build --wait --wait-timeout 180
if ($LASTEXITCODE -ne 0) { throw 'Docker startup failed. Check docker compose logs.' }
docker compose -p gomsbook-auditor ps
& "$PSScriptRoot\Test-Auditor.ps1"
