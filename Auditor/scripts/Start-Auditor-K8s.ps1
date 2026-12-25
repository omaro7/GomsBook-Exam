$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$ctx = 'docker-desktop'; $ns = 'gomsbook-auditor'
function K { & kubectl --context $ctx @args; if ($LASTEXITCODE -ne 0) { throw "kubectl failed: $($args -join ' ')" } }
function D { & docker @args; if ($LASTEXITCODE -ne 0) { throw "docker failed: $($args -join ' ')" } }
K get nodes
K wait --for=condition=Ready nodes --all --timeout=180s
D info --format '{{.ServerVersion}}'
D build -t gomsbook-auditor-api:0.10.0 ./api
D build -t gomsbook-auditor-worker:0.4.0 ./worker
D build -t gomsbook-auditor-web:0.10.0 -f web/Dockerfile .
K apply -f deploy/k8s/namespace.yaml
$secret = K -n $ns get secret db-secret --ignore-not-found -o name
if (!$secret) {
    $existing = K -n $ns get pvc mysql-data-db-0 --ignore-not-found -o name
    if ($existing) { throw 'Existing MySQL PVC without Secret. Recover original credentials before starting.' }
    $data = @{MYSQL_PASSWORD=[guid]::NewGuid().ToString('N'); MYSQL_ROOT_PASSWORD=[guid]::NewGuid().ToString('N')}
    $manifest = @{apiVersion='v1';kind='Secret';metadata=@{name='db-secret';namespace=$ns};type='Opaque';stringData=$data}
    $manifest | ConvertTo-Json -Depth 6 -Compress | kubectl --context $ctx create -f -
    if ($LASTEXITCODE -ne 0) { throw 'Secret creation failed.' }
}
K apply -k deploy/k8s
K -n $ns rollout status statefulset/db --timeout=600s
# Recreate local-image pods so same-tag rebuilds take effect.
foreach ($name in @('api','worker','web')) {
    K -n $ns rollout restart "deployment/$name"
    K -n $ns rollout status "deployment/$name" --timeout=600s
}
K -n $ns get pods,svc,pvc
Write-Host '[OK] Run scripts/Open-Auditor-K8s.ps1 in a separate terminal, then scripts/Test-Auditor-K8s.ps1.'
