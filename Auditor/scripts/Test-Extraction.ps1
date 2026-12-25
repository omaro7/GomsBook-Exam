param([int]$Port=18080)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$root="http://127.0.0.1:$Port/auditor/api/v1"
$base="$root/extractions"
$cred=Get-Credential -Message 'Auditor administrator'
$headers=@{'X-Admin-Request'='1'}
$body=@{username=$cred.UserName;password=$cred.GetNetworkCredential().Password} | ConvertTo-Json -Compress
$null=Invoke-RestMethod "$root/admin/auth/login" -Method Post -ContentType 'application/json' -Headers $headers -Body $body -SessionVariable adminSession
$body=$null
Add-Type -AssemblyName System.Net.Http
$handler=New-Object System.Net.Http.HttpClientHandler
$handler.CookieContainer=$adminSession.Cookies
$client=New-Object System.Net.Http.HttpClient($handler)
$client.DefaultRequestHeaders.Add('X-Admin-Request','1')
try {
 foreach ($kind in @('pdf','xlsx')) {
    $file="tests/fixtures/sample-questions.$kind"
    $form=New-Object System.Net.Http.MultipartFormDataContent
    try {
      $form.Add([System.Net.Http.StringContent]::new('2099'),'year')
      $part=[System.Net.Http.ByteArrayContent]::new([IO.File]::ReadAllBytes((Resolve-Path $file).Path))
      $form.Add($part,'file',[IO.Path]::GetFileName($file))
      if ($kind -eq 'pdf') {
        $part=[System.Net.Http.ByteArrayContent]::new([IO.File]::ReadAllBytes((Resolve-Path 'tests/fixtures/sample-answers.pdf').Path))
        $form.Add($part,'answer_file','sample-answers.pdf')
      }
      $resp=$client.PostAsync($base,$form).GetAwaiter().GetResult()
      try { $null=$resp.EnsureSuccessStatusCode();$id=($resp.Content.ReadAsStringAsync().GetAwaiter().GetResult() | ConvertFrom-Json).id } finally { $resp.Dispose() }
    } finally { $form.Dispose() }
    $deadline=(Get-Date).AddSeconds(150)
    do {
        $job=Invoke-RestMethod "$base/$id" -WebSession $adminSession
        if ($job.status -notin @('QUEUED','RUNNING')) { break }
        Start-Sleep -Seconds 2
    } while ((Get-Date) -lt $deadline)
    if ($job.status -notin @('REVIEW_REQUIRED','APPROVED') -or $job.result.questions.Count -ne 2 -or $job.issues.Count -ne 0) { throw "Extraction smoke test failed: $kind / $($job.status)" }
    Write-Host "[PASS] $kind / 2 questions / $($job.status). Test year 2099; do not approve or import sample data."
 }
} finally {
 $client.Dispose()
 $null=Invoke-RestMethod "$root/admin/auth/logout" -Method Post -Headers $headers -WebSession $adminSession
}
