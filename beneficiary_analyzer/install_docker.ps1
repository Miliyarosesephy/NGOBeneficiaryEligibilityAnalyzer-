# install_docker.ps1 - PowerShell script to download and install Docker Desktop on Windows
# ---------------------------------------------------------------
# This script automates the download of the latest Docker Desktop installer (MSI) and runs it silently.
# It works on Windows 10/11 with PowerShell 5.1+.
# ---------------------------------------------------------------
# NOTE: You may need to run PowerShell as Administrator and allow script execution:
#   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
# ---------------------------------------------------------------

# 1. Define download URL (Docker provides a stable "latest" link)
$downloadUrl = "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"

# 2. Define temporary path for the installer
$installerPath = "$env:TEMP\DockerDesktopInstaller.exe"

Write-Host "Downloading Docker Desktop installer..." -ForegroundColor Cyan
try {
    Invoke-WebRequest -Uri $downloadUrl -OutFile $installerPath -UseBasicParsing -ErrorAction Stop
    Write-Host "Download completed: $installerPath" -ForegroundColor Green
} catch {
    Write-Error "Failed to download Docker Desktop: $_"
    exit 1
}

# 3. Run the installer silently (Docker Desktop supports /quiet and /passive)
Write-Host "Installing Docker Desktop (this may take a few minutes)..." -ForegroundColor Cyan
$installArgs = "/quiet"
$process = Start-Process -FilePath $installerPath -ArgumentList $installArgs -Wait -PassThru -ErrorAction Stop
if ($process.ExitCode -ne 0) {
    Write-Error "Docker Desktop installer exited with code $($process.ExitCode)."
    exit $process.ExitCode
}

# 4. Clean up installer file
Remove-Item $installerPath -Force

# 5. Verify installation
Write-Host "Verifying Docker installation..." -ForegroundColor Cyan
try {
    docker version
    Write-Host "Docker Desktop installed successfully!" -ForegroundColor Green
} catch {
    Write-Warning "Docker command not found. You may need to restart your terminal or log out/in."
}
