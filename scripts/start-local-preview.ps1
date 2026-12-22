param([string[]]$Services=@('api','web','secure-web','livekit','preview-tls'))
$ErrorActionPreference='Stop'
$previewRoot=Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $previewRoot
try {
    if(-not (Test-Path -LiteralPath '.env.preview.local')){throw 'Missing local preview configuration. See docs/LOCAL-PREVIEW.fa.md.'}
    $allowedServices=@('api','web','secure-web','livekit','preview-tls','ai-worker')
    foreach($service in $Services){if($service -notin $allowedServices){throw 'Only preview application services are allowed; databases and volumes are excluded.'}}
    $composeArgs=@('compose','--env-file','.env','--env-file','.env.preview.local','-f','docker-compose.qa.yml','-f','docker-compose.preview-email.yml','-f','docker-compose.lan.yml','-f','docker-compose.voice-preview.yml','-f','docker-compose.phone-preview.yml','up','-d','--no-deps')+$Services
    & docker @composeArgs
    if($LASTEXITCODE -ne 0){throw 'Preview startup failed.'}
} finally {Pop-Location}
