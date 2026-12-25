$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$port = 18080
if (Test-Path '.env') {
    $line = Get-Content '.env' | Where-Object { $_ -match '^WEB_PORT=\d+$' } | Select-Object -First 1
    if ($line) { $port = [int]($line.Split('=')[1]) }
}
if ($env:WEB_PORT) { $port = [int]$env:WEB_PORT }
$base = "http://localhost:$port/auditor"
$web = Invoke-WebRequest -UseBasicParsing "$base/" -TimeoutSec 10
if ($web.StatusCode -ne 200) { throw 'Web failed.' }
$health = Invoke-RestMethod "$base/api/v1/health" -TimeoutSec 10
if ($health.status -ne 'ok') { throw 'API health failed.' }
$status = Invoke-RestMethod "$base/api/v1/system/status" -TimeoutSec 10
if ($status.api -ne 'ok' -or $status.database -ne 'ok' -or $status.worker -ne 'ok' -or $status.schema_version -ne '0.10.0') { throw 'System status failed.' }
$docs = Invoke-WebRequest -UseBasicParsing "$base/api/docs" -TimeoutSec 10
$spec = Invoke-RestMethod "$base/api/openapi.json" -TimeoutSec 10
if ($docs.StatusCode -ne 200 -or $spec.info.version -ne '0.10.0') { throw 'OpenAPI failed.' }
$status | ConvertTo-Json
Write-Host "[PASS] Web, API, DB, Worker, OpenAPI: $base/"
