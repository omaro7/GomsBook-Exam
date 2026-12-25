$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
docker compose -p gomsbook-auditor down
if ($LASTEXITCODE -ne 0) { throw 'Docker shutdown failed.' }
