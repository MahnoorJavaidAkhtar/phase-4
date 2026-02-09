# Docker Desktop Fix Script
# Run this in PowerShell as Administrator

Write-Host "=== Docker Desktop Fix Script ===" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

Write-Host "Step 1: Stopping Docker Desktop..." -ForegroundColor Yellow
Get-Process | Where-Object {$_.ProcessName -match "Docker"} | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 3

Write-Host "Step 2: Shutting down WSL2..." -ForegroundColor Yellow
wsl --shutdown
Start-Sleep -Seconds 5

Write-Host "Step 3: Unregistering Docker WSL distributions..." -ForegroundColor Yellow
wsl --unregister docker-desktop 2>$null
wsl --unregister docker-desktop-data 2>$null
Start-Sleep -Seconds 3

Write-Host "Step 4: Starting Docker Desktop..." -ForegroundColor Yellow
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"

Write-Host ""
Write-Host "Waiting 90 seconds for Docker Desktop to initialize..." -ForegroundColor Yellow
Write-Host "Please wait patiently..." -ForegroundColor Cyan

for ($i = 90; $i -gt 0; $i--) {
    Write-Progress -Activity "Waiting for Docker Desktop" -Status "$i seconds remaining" -PercentComplete ((90-$i)/90*100)
    Start-Sleep -Seconds 1
}

Write-Host ""
Write-Host "Step 5: Testing Docker..." -ForegroundColor Yellow

$maxAttempts = 10
$attempt = 0
$dockerWorking = $false

while ($attempt -lt $maxAttempts -and -not $dockerWorking) {
    $attempt++
    Write-Host "Attempt $attempt of $maxAttempts..." -ForegroundColor Cyan

    try {
        $result = docker ps 2>&1
        if ($LASTEXITCODE -eq 0) {
            $dockerWorking = $true
            Write-Host ""
            Write-Host "SUCCESS! Docker is working!" -ForegroundColor Green
            Write-Host ""
            docker version
            break
        }
    } catch {
        # Continue trying
    }

    if (-not $dockerWorking) {
        Write-Host "Docker not ready yet, waiting 10 more seconds..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
    }
}

Write-Host ""
if ($dockerWorking) {
    Write-Host "=== Docker Desktop is Fixed! ===" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next step: Run the deployment script" -ForegroundColor Cyan
    Write-Host "  .\deploy-to-minikube.ps1" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "=== Docker Desktop Still Not Working ===" -ForegroundColor Red
    Write-Host ""
    Write-Host "Manual fix required:" -ForegroundColor Yellow
    Write-Host "1. Close Docker Desktop completely" -ForegroundColor White
    Write-Host "2. Uninstall Docker Desktop from Windows Settings" -ForegroundColor White
    Write-Host "3. Delete these folders:" -ForegroundColor White
    Write-Host "   - C:\Users\$env:USERNAME\.docker" -ForegroundColor Gray
    Write-Host "   - C:\Users\$env:USERNAME\AppData\Local\Docker" -ForegroundColor Gray
    Write-Host "4. Restart your computer" -ForegroundColor White
    Write-Host "5. Download and install Docker Desktop from:" -ForegroundColor White
    Write-Host "   https://www.docker.com/products/docker-desktop" -ForegroundColor Cyan
    Write-Host "6. Wait 5 minutes after installation" -ForegroundColor White
    Write-Host "7. Run this script again" -ForegroundColor White
    Write-Host ""
}
