$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location $projectRoot
New-Item -ItemType Directory -Force -Path (Join-Path $projectRoot '.cache') | Out-Null
Start-Transcript -Path (Join-Path $projectRoot '.cache/docker-start.log') -Append
try {

$dockerCandidates = @(
    'C:\Program Files\Docker\Docker\resources\bin\docker.exe',
    (Join-Path $env:LOCALAPPDATA 'Programs\DockerDesktop\resources\bin\docker.exe')
)
$docker = $dockerCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $docker) { throw 'Docker Desktop is not installed. Finish installation first.' }
$dockerBin = Split-Path $docker -Parent
$env:PATH = "$dockerBin;$env:PATH"

function Test-DockerReady {
    try {
        $serverVersion = & $docker info --format '{{.ServerVersion}}' 2>$null
        return ($LASTEXITCODE -eq 0 -and -not [string]::IsNullOrWhiteSpace($serverVersion))
    } catch { return $false }
}
if (-not (Test-DockerReady)) {
    $desktop = Join-Path (Split-Path (Split-Path $dockerBin -Parent) -Parent) 'Docker Desktop.exe'
    if (Test-Path -LiteralPath $desktop) {
        Start-Process -FilePath $desktop -WindowStyle Hidden
    }
    $ready = $false
    for ($attempt = 0; $attempt -lt 60; $attempt++) {
        Start-Sleep -Seconds 3
        if (Test-DockerReady) { $ready = $true; break }
    }
    if (-not $ready) { throw 'Docker engine is not ready. Restart Windows if the WSL installation requested it, then run this script again.' }
}

& $docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Docker Compose configuration is invalid.' }
& $docker compose up --build --detach --wait --wait-timeout 180
if ($LASTEXITCODE -ne 0) {
    & $docker compose ps
    & $docker compose logs --tail 50 backend frontend
    throw 'The Docker stack did not become ready.'
}
& $docker compose ps
$health = Invoke-RestMethod 'http://localhost:8000/health' -TimeoutSec 15
if ($health.status -ne 'ok') { throw 'Backend health check failed.' }
$products = Invoke-RestMethod 'http://localhost:8000/api/v1/products' -TimeoutSec 15
$page = Invoke-WebRequest 'http://localhost:3000' -UseBasicParsing -TimeoutSec 30
Write-Output "Frontend HTTP: $($page.StatusCode); products: $($products.Count)"
Write-Output 'Shop: http://localhost:3000'
Write-Output 'API docs: http://localhost:8000/api/docs'
Write-Output 'Mailpit: http://localhost:8025'
} finally {
    Stop-Transcript
}
