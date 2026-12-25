$ErrorActionPreference = 'Stop'
$ctx = 'docker-desktop'; $ns = 'gomsbook-auditor'
kubectl --context $ctx -n $ns scale deployment web api worker --replicas=0
if ($LASTEXITCODE -ne 0) { throw 'Deployment scale down failed.' }
kubectl --context $ctx -n $ns wait --for=delete pod -l 'app in (web,api,worker)' --timeout=180s
# No pods may already exist; check remaining pods rather than trusting wait exit alone.
$remaining = kubectl --context $ctx -n $ns get pods -l 'app in (web,api,worker)' -o name
if ($LASTEXITCODE -ne 0 -or $remaining) { throw 'Application pods not fully stopped.' }
kubectl --context $ctx -n $ns scale statefulset db --replicas=0
if ($LASTEXITCODE -ne 0) { throw 'Database scale down failed.' }
Write-Host '[OK] Workloads scaled to zero. Namespace, Secret, and PVCs retained.'
