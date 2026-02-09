# Todo App Deployment to Minikube
# PowerShell deployment script

Write-Host "=== Todo App Deployment to Minikube ===" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
Write-Host "Checking Docker status..." -ForegroundColor Yellow
try {
    docker ps | Out-Null
    Write-Host "Docker is running" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Docker is not running. Please start Docker Desktop and try again." -ForegroundColor Red
    Write-Host ""
    Write-Host "To fix Docker Desktop issues:" -ForegroundColor Yellow
    Write-Host "1. Close Docker Desktop completely"
    Write-Host "2. Open PowerShell as Administrator and run:"
    Write-Host "   wsl --shutdown"
    Write-Host "3. Restart Docker Desktop"
    Write-Host "4. Wait 30-60 seconds for it to fully start"
    Write-Host "5. Run this script again"
    exit 1
}

# Check if minikube is running
Write-Host ""
Write-Host "Checking minikube status..." -ForegroundColor Yellow
$minikubeStatus = minikube status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Starting minikube..." -ForegroundColor Yellow
    minikube start --driver=docker
} else {
    Write-Host "Minikube is already running" -ForegroundColor Green
}

# Build Docker images
Write-Host ""
Write-Host "Building Docker images..." -ForegroundColor Cyan
Write-Host "Building backend image..." -ForegroundColor Yellow
docker build -t todo-backend:v1.0.0 ./backend
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Backend build failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Building frontend image..." -ForegroundColor Yellow
docker build -t todo-frontend:v1.0.0 ./frontend
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Frontend build failed" -ForegroundColor Red
    exit 1
}

# Load images into minikube
Write-Host ""
Write-Host "Loading images into minikube..." -ForegroundColor Cyan
minikube image load todo-backend:v1.0.0
minikube image load todo-frontend:v1.0.0

# Verify images are loaded
Write-Host ""
Write-Host "Verifying images in minikube..." -ForegroundColor Yellow
minikube image ls | Select-String "todo"

# Create secrets if they don't exist
Write-Host ""
Write-Host "Setting up secrets..." -ForegroundColor Cyan
if (-not (Test-Path "k8s/overlays/dev/secrets.yaml")) {
    Write-Host "Creating secrets.yaml from example..." -ForegroundColor Yellow
    Copy-Item "k8s/overlays/dev/secrets.yaml.example" "k8s/overlays/dev/secrets.yaml"
    Write-Host "WARNING: Using example secrets. Please update k8s/overlays/dev/secrets.yaml with real values." -ForegroundColor Yellow
}

# Deploy using kustomize
Write-Host ""
Write-Host "Deploying application to minikube..." -ForegroundColor Cyan
kubectl apply -k k8s/overlays/dev

# Wait for deployments to be ready
Write-Host ""
Write-Host "Waiting for deployments to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=available --timeout=300s deployment/backend -n todo-app
kubectl wait --for=condition=available --timeout=300s deployment/frontend -n todo-app

# Get service URLs
Write-Host ""
Write-Host "=== Deployment Complete ===" -ForegroundColor Green
Write-Host ""
Write-Host "Getting service URLs..." -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend API:" -ForegroundColor Yellow
minikube service backend -n todo-app --url
Write-Host ""
Write-Host "Frontend:" -ForegroundColor Yellow
minikube service frontend -n todo-app --url
Write-Host ""
Write-Host "To access the services, run:" -ForegroundColor Cyan
Write-Host "  minikube service frontend -n todo-app"
Write-Host "  minikube service backend -n todo-app"
Write-Host ""
Write-Host "To view pods:" -ForegroundColor Cyan
Write-Host "  kubectl get pods -n todo-app"
Write-Host ""
Write-Host "To view logs:" -ForegroundColor Cyan
Write-Host "  kubectl logs -f deployment/backend -n todo-app"
Write-Host "  kubectl logs -f deployment/frontend -n todo-app"
