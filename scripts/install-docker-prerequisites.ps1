$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$logDir = Join-Path $projectRoot '.cache/installers'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
Start-Transcript -Path (Join-Path $logDir 'setup.log') -Append
try {
    foreach ($feature in @('VirtualMachinePlatform', 'Microsoft-Windows-Subsystem-Linux')) {
        $result = Enable-WindowsOptionalFeature -Online -FeatureName $feature -All -NoRestart
        Write-Output "$feature restart required: $($result.RestartNeeded)"
    }
    $wslInstaller = 'C:\Users\lohesama\AppData\Local\Temp\WinGet\Microsoft.WSL.3.0.5\wsl.3.0.5.0.x64.msi'
    $signature = Get-AuthenticodeSignature -LiteralPath $wslInstaller
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'Microsoft Corporation') {
        throw 'WSL installer signature verification failed.'
    }
    $msiLog = Join-Path $logDir 'wsl-install.log'
    $wslProcess = Start-Process msiexec.exe -ArgumentList @('/i', ('"' + $wslInstaller + '"'), '/qn', '/norestart', '/L*v', ('"' + $msiLog + '"')) -Wait -PassThru -WindowStyle Hidden
    Write-Output "WSL installer exit code: $($wslProcess.ExitCode)"
    if ($wslProcess.ExitCode -notin @(0, 3010)) { throw "WSL installation failed: $($wslProcess.ExitCode)" }
    $dockerInstaller = Join-Path $logDir 'DockerDesktopInstaller.exe'
    $signature = Get-AuthenticodeSignature -LiteralPath $dockerInstaller
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'O=Docker Inc') {
        throw 'Docker installer signature verification failed.'
    }
    $dockerProcess = Start-Process -FilePath $dockerInstaller -ArgumentList @('install', '--quiet', '--accept-license', '--backend=wsl-2') -Wait -PassThru -WindowStyle Hidden
    Write-Output "Docker installer exit code: $($dockerProcess.ExitCode)"
    if ($dockerProcess.ExitCode -notin @(0, 3010)) { throw "Docker installation failed: $($dockerProcess.ExitCode)" }
    'Installation completed. A Windows restart may be required before Docker can start.' | Set-Content (Join-Path $logDir 'setup-complete.txt')
} catch {
    $_ | Out-String | Set-Content (Join-Path $logDir 'setup-error.txt')
    throw
} finally {
    Stop-Transcript
}
