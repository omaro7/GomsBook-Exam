param([int]$Port = 18081)
$ErrorActionPreference = 'Stop'
Write-Host "Web: http://127.0.0.1:$Port/auditor/ (Ctrl+C to stop forwarding)"
kubectl --context docker-desktop -n gomsbook-auditor port-forward --address 127.0.0.1 service/web "${Port}:80"
if ($LASTEXITCODE -ne 0) { throw 'Port forward failed.' }
