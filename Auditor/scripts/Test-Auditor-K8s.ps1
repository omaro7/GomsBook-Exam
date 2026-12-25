param([int]$Port = 18081)
$ErrorActionPreference = 'Stop'
kubectl --context docker-desktop -n gomsbook-auditor get pods,svc,pvc
if ($LASTEXITCODE -ne 0) { throw 'Kubernetes query failed.' }
$base = "http://127.0.0.1:$Port/auditor"
$web = Invoke-WebRequest -UseBasicParsing "$base/" -TimeoutSec 10
$health = Invoke-RestMethod "$base/api/v1/health" -TimeoutSec 10
$status = Invoke-RestMethod "$base/api/v1/system/status" -TimeoutSec 10
$docs = Invoke-WebRequest -UseBasicParsing "$base/api/docs" -TimeoutSec 10
$spec = Invoke-RestMethod "$base/api/openapi.json" -TimeoutSec 10
if ($web.StatusCode -ne 200 -or $health.status -ne 'ok' -or $status.api -ne 'ok' -or $status.database -ne 'ok' -or $status.worker -ne 'ok' -or $status.schema_version -ne '0.10.0' -or $docs.StatusCode -ne 200 -or $spec.info.version -ne '0.10.0') { throw 'Integration test failed.' }
$status | ConvertTo-Json
Write-Host '[PASS] Kubernetes Web, API, DB, Worker, OpenAPI.'
