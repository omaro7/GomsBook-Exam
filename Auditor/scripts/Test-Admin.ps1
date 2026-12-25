param([int]$Port=18080)
$ErrorActionPreference='Stop'
$root="http://127.0.0.1:$Port/auditor"
$api="$root/api/v1"
function Expect-401([string]$url) {
 try { $null=Invoke-WebRequest -UseBasicParsing $url -TimeoutSec 10; throw 'Unauthenticated access succeeded' }
 catch { if (!$_.Exception.Response -or [int]$_.Exception.Response.StatusCode -ne 401) { throw } }
}
$null=Invoke-WebRequest -UseBasicParsing "$root/admin/"
Expect-401 "$api/extractions"
Expect-401 "$api/admin/auth/me"
$cred=Get-Credential -Message 'Auditor administrator'
$headers=@{'X-Admin-Request'='1'}
$body=@{username=$cred.UserName;password=$cred.GetNetworkCredential().Password} | ConvertTo-Json -Compress
$null=Invoke-RestMethod "$api/admin/auth/login" -Method Post -ContentType 'application/json' -Headers $headers -Body $body -SessionVariable adminSession
$body=$null
$me=Invoke-RestMethod "$api/admin/auth/me" -WebSession $adminSession
if ($me.username -ne $cred.UserName.ToLowerInvariant()) { throw 'Unexpected username' }
$null=Invoke-RestMethod "$api/extractions" -WebSession $adminSession
$null=Invoke-RestMethod "$api/admin/auth/logout" -Method Post -Headers $headers -WebSession $adminSession
try { $null=Invoke-WebRequest -UseBasicParsing "$api/extractions" -WebSession $adminSession; throw 'Logged-out access succeeded' }
catch { if (!$_.Exception.Response -or [int]$_.Exception.Response.StatusCode -ne 401) { throw } }
Write-Host '[PASS] Admin page, anonymous access denied, login, extraction access, logout.'
