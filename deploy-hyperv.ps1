# Todo App Deployment to Minikube (Hyper-V Driver)
# Run this script in PowerShell AS ADMINISTRATOR

Write-Host "=== Todo App Deployment to Minikube (Hyper-V) ===" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    Write-Host ""
    Write-Host "To run as Administrator:" -ForegroundColor Yellow
    Write-Host "1. Press Windows key"
    Write-Host "2. Type 'PowerShell'"
    Write-Host "3. Right-click 'Windows PowerShell'"
    Write-Host "4. Click 'Run as Administrator'"
    Write-Host "5. Navigate to: cd D:\phase-04"
    Write-Host "6. Run: .\deploy-hyperv.ps1"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Running as Administrator - OK" -ForegroundColor Green
Write-Host ""

# Check if Hyper-V is available
Write-Host "Checking Hyper-V availability..." -ForegroundColor Yellow
$hyperv = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All
if ($hyperv.State -ne "Enabled") {
    Write-Host "ERROR: Hyper-V is not enabled" -ForegroundColor Red
    Write-Host ""
    Write-Host "To enable Hyper-V:" -ForegroundColor Yellow
    Write-Host "1. Open Control Panel"
    Write-Host "2. Go to Programs > Turn Windows features on or off"
    Write-Host "3. Check 'Hyper-V'"
    Write-Host "4. Restart your computer"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "Hyper-V is enabled - OK" -ForegroundColor Green
Write-Host ""

# Stop any existing minikube cluster
Write-Host "Checking for existing minikube cluster..." -ForegroundColor Yellow
$minikubeStatus = minikube status 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "Stopping existing minikube cluster..." -ForegroundColor Yellow
    minikube stop
    Write-Host "Deleting existing minikube cluster..." -ForegroundColor Yellow
    minikube delete
}
Write-Host ""

# Start minikube with Hyper-V driver
Write-Host "Starting minikube with Hyper-V driver..." -ForegroundColor Cyan
Write-Host "This may take 2-3 minutes..." -ForegroundColor Yellow
minikube start --driver=hyperv --memory=4096 --cpus=2
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to start minikube with Hyper-V" -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Ensure Hyper-V is fully enabled and computer was restarted"
    Write-Host "2. Check if any other virtualization software is running (VirtualBox, VMware)"
    Write-Host "3. Try running: minikube delete"
    Write-Host "4. Then run this script again"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "Minikube started successfully" -ForegroundColor Green
Write-Host ""

# Configure kubectl to use minikube
Write-Host "Configuring kubectl..." -ForegroundColor Yellow
kubectl config use-context minikube
Write-Host ""

# Set minikube docker environment
Write-Host "Setting up Docker environment for minikube..." -ForegroundColor Cyan
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
Write-Host ""

# Build Docker images
Write-Host "Building Docker images..." -ForegroundColor Cyan
Write-Host ""
Write-Host "Building backend image (this may take 2-3 minutes)..." -ForegroundColor Yellow
docker build -t todo-backend:v1.0.0 ./backend
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Backend build failed" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "Backend image built successfully" -ForegroundColor Green
Write-Host ""

Write-Host "Building frontend image (this may take 3-5 minutes)..." -ForegroundColor Yellow
docker build -t todo-frontend:v1.0.0 ./frontend
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Frontend build failed" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "Frontend image built successfully" -ForegroundColor Green
Write-Host ""

# Verify images
Write-Host "Verifying images..." -ForegroundColor Yellow
docker images | Select-String "todo"
Write-Host ""

# Create secrets if they don't exist
Write-Host "Setting up secrets..." -ForegroundColor Cyan
if (-not (Test-Path "k8s/overlays/dev/secrets.yaml")) {
    Write-Host "Creating secrets.yaml from example..." -ForegroundColor Yellow
    Copy-Item "k8s/overlays/dev/secrets.yaml.example" "k8s/overlays/dev/secrets.yaml"
    Write-Host "Using example secrets for development" -ForegroundColor Yellow
}
Write-Host ""

# Deploy using kustomize
Write-Host "Deploying application to Kubernetes..." -ForegroundColor Cyan
kubectl apply -k k8s/overlays/dev
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Deployment failed" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Wait for deployments to be ready
Write-Host "Waiting for deployments to be ready (max 5 minutes)..." -ForegroundColor Yellow
Write-Host "This may take a while as pods are starting up..." -ForegroundColor Yellow
Write-Host ""

Write-Host "Waiting for backend..." -ForegroundColor Yellow
kubectl wait --for=condition=available --timeout=300s deployment/backend -n todo-app 2>&1
$backendReady = $LASTEXITCODE -eq 0

Write-Host "Waiting for frontend..." -ForegroundColor Yellow
kubectl wait --for=condition=available --timeout=300s deployment/frontend -n todo-app 2>&1
$frontendReady = $LASTEXITCODE -eq 0

Write-Host ""

# Check pod status
Write-Host "Checking pod status..." -ForegroundColor Cyan
kubectl get pods -n todo-app
Write-Host ""

if (-not $backendReady -or -not $frontendReady) {
    Write-Host "WARNING: Some deployments may not be ready yet" -ForegroundColor Yellow
    Write-Host "Check pod status with: kubectl get pods -n todo-app" -ForegroundColor Yellow
    Write-Host "Check logs with: kubectl logs -f deployment/backend -n todo-app" -ForegroundColor Yellow
    Write-Host ""
}

# Get service URLs
Write-Host "=== Deployment Complete ===" -ForegroundColor Green
Write-Host ""
Write-Host "Getting service URLs..." -ForegroundColor Cyan
Write-Host ""

Write-Host "Backend API URL:" -ForegroundColor Yellow
$backendUrl = minikube service backend -n todo-app --url
Write-Host $backendUrl -ForegroundColor White
Write-Host ""

Write-Host "Frontend URL:" -ForegroundColor Yellow
$frontendUrl = minikube service frontend -n todo-app --url
Write-Host $frontendUrl -ForegroundColor White
Write-Host ""

Write-Host "=== Access Your Application ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "To open the frontend in your browser, run:" -ForegroundColor Yellow
Write-Host "  minikube service frontend -n todo-app" -ForegroundColor White
Write-Host ""
Write-Host "To open the backend API, run:" -ForegroundColor Yellow
Write-Host "  minikube service backend -n todo-app" -ForegroundColor White
Write-Host ""

Write-Host "=== Useful Commands ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "View all pods:" -ForegroundColor Yellow
Write-Host "  kubectl get pods -n todo-app" -ForegroundColor White
Write-Host ""
Write-Host "View backend logs:" -ForegroundColor Yellow
Write-Host "  kubectl logs -f deployment/backend -n todo-app" -ForegroundColor White
Write-Host ""
Write-Host "View frontend logs:" -ForegroundColor Yellow
Write-Host "  kubectl logs -f deployment/frontend -n todo-app" -ForegroundColor White
Write-Host ""
Write-Host "View all services:" -ForegroundColor Yellow
Write-Host "  kubectl get svc -n todo-app" -ForegroundColor White
Write-Host ""
Write-Host "Stop minikube:" -ForegroundColor Yellow
Write-Host "  minikube stop" -ForegroundColor White
Write-Host ""

Write-Host "=== Deployment Summary ===" -ForegroundColor Green
Write-Host "✓ Minikube started with Hyper-V driver" -ForegroundColor Green
Write-Host "✓ Docker images built" -ForegroundColor Green
Write-Host "✓ Application deployed to Kubernetes" -ForegroundColor Green
Write-Host "✓ Services are accessible via minikube" -ForegroundColor Green
Write-Host ""

Read-Host "Press Enter to exit"
