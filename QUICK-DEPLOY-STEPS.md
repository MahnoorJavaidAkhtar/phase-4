# Quick Kubernetes Deployment Steps

## Problem
Docker Desktop WSL backend is missing/corrupted. Cannot use Docker driver for minikube.

## FASTEST SOLUTION (5-10 minutes)

### Step 1: Open PowerShell as Administrator
1. Press Windows key
2. Type "PowerShell"
3. Right-click "Windows PowerShell"
4. Click "Run as Administrator"

### Step 2: Start Minikube with Hyper-V
```powershell
cd D:\phase-04
minikube start --driver=hyperv
```

Wait 2-3 minutes for minikube to start.

### Step 3: Build and Deploy
```powershell
# Set minikube docker environment
& minikube -p minikube docker-env --shell powershell | Invoke-Expression

# Build images
docker build -t todo-backend:v1.0.0 ./backend
docker build -t todo-frontend:v1.0.0 ./frontend

# Deploy to Kubernetes
kubectl apply -k k8s/overlays/dev

# Wait for pods to be ready
kubectl wait --for=condition=available --timeout=300s deployment/backend -n todo-app
kubectl wait --for=condition=available --timeout=300s deployment/frontend -n todo-app

# Get URLs
minikube service frontend -n todo-app --url
minikube service backend -n todo-app --url
```

### Step 4: Access Application
```powershell
# Open in browser
minikube service frontend -n todo-app
```

## Alternative: Fix Docker Desktop (15-20 minutes)

If Hyper-V doesn't work, fix Docker Desktop:

### Option A: Reset Docker Desktop
```powershell
# Run as Administrator
wsl --shutdown
wsl --unregister docker-desktop
wsl --unregister docker-desktop-data

# Restart Docker Desktop from Start Menu
# Wait 3-5 minutes for initialization
```

### Option B: Reinstall Docker Desktop
1. Uninstall Docker Desktop from Control Panel
2. Delete folders:
   - `C:\Users\USER\.docker`
   - `C:\Users\USER\AppData\Local\Docker`
3. Restart Windows
4. Download from https://www.docker.com/products/docker-desktop
5. Install with WSL2 backend enabled
6. Wait for initialization

Then use Docker driver:
```powershell
minikube start --driver=docker
```

## Verification Commands

```powershell
# Check minikube status
minikube status

# Check pods
kubectl get pods -n todo-app

# Check services
kubectl get svc -n todo-app

# View logs
kubectl logs -f deployment/backend -n todo-app
kubectl logs -f deployment/frontend -n todo-app
```

## Troubleshooting

### If Hyper-V fails
- Ensure Hyper-V is enabled in Windows Features
- Ensure you're running PowerShell as Administrator
- Check: `Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V`

### If builds fail
- Check Docker is running: `docker ps`
- Check minikube docker-env is set: `docker images`

### If pods don't start
- Check events: `kubectl get events -n todo-app --sort-by='.lastTimestamp'`
- Check pod details: `kubectl describe pod <pod-name> -n todo-app`
