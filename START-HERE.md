# COMPLETE DEPLOYMENT GUIDE

## Step 1: Fix Docker Desktop

**Run this command in PowerShell as Administrator:**

```powershell
.\fix-docker.ps1
```

**How to run as Administrator:**
1. Press Windows key
2. Type "PowerShell"
3. Right-click "Windows PowerShell"
4. Select "Run as administrator"
5. Navigate to your project folder: `cd C:\Users\USER\Desktop\phase-04`
6. Run: `.\fix-docker.ps1`

**What this script does:**
- Stops all Docker processes
- Shuts down WSL2
- Unregisters corrupted Docker distributions
- Restarts Docker Desktop
- Waits 90 seconds for initialization
- Tests if Docker is working

**Expected result:**
```
SUCCESS! Docker is working!
```

---

## Step 2: Deploy to Kubernetes

**Once Docker is working, run:**

```powershell
.\deploy-to-minikube.ps1
```

**What this script does:**
1. Verifies Docker is running
2. Starts/verifies minikube
3. Builds backend Docker image (5 min)
4. Builds frontend Docker image (5 min)
5. Loads both images into minikube (2 min)
6. Creates secrets configuration
7. Deploys all services to Kubernetes
8. Waits for pods to be ready
9. Shows you the service URLs

**Total time: ~15 minutes**

---

## Step 3: Access Your Application

After deployment completes, you'll see:

```
Backend API:
http://192.168.49.2:30800

Frontend:
http://192.168.49.2:30300
```

**To open in browser:**
```powershell
minikube service frontend -n todo-app
```

---

## If Docker Fix Fails

If `fix-docker.ps1` doesn't work, do this manually:

### Complete Reinstall (15 minutes)

1. **Uninstall Docker Desktop**
   - Windows Settings → Apps → Docker Desktop → Uninstall

2. **Delete these folders:**
   ```powershell
   Remove-Item -Recurse -Force "$env:USERPROFILE\.docker" -ErrorAction SilentlyContinue
   Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Docker" -ErrorAction SilentlyContinue
   ```

3. **Restart your computer**

4. **Download Docker Desktop**
   - Visit: https://www.docker.com/products/docker-desktop
   - Download and install

5. **Wait 5 minutes** after installation

6. **Test Docker:**
   ```powershell
   docker ps
   ```

7. **Run deployment:**
   ```powershell
   .\deploy-to-minikube.ps1
   ```

---

## Troubleshooting

### Docker still not working after fix script?
```powershell
# Check Docker Desktop status
Get-Process | Where-Object {$_.ProcessName -match "Docker"}

# Check WSL2 status
wsl --list --verbose

# Restart Docker service
Restart-Service -Name "com.docker.service" -Force
```

### Deployment fails?
```powershell
# Check minikube status
minikube status

# Check Docker images
docker images | grep todo

# Check Kubernetes pods
kubectl get pods -n todo-app

# View logs
kubectl logs -f deployment/backend -n todo-app
```

### Can't access the application?
```powershell
# Get service URLs
minikube service list -n todo-app

# Open frontend in browser
minikube service frontend -n todo-app

# Check if pods are running
kubectl get pods -n todo-app
```

---

## Quick Reference

### Useful Commands

**Check everything:**
```powershell
# Docker
docker ps

# Minikube
minikube status

# Kubernetes
kubectl get all -n todo-app
```

**View logs:**
```powershell
kubectl logs -f deployment/backend -n todo-app
kubectl logs -f deployment/frontend -n todo-app
kubectl logs -f deployment/postgres -n todo-app
```

**Restart deployment:**
```powershell
kubectl rollout restart deployment/backend -n todo-app
kubectl rollout restart deployment/frontend -n todo-app
```

**Delete and redeploy:**
```powershell
kubectl delete -k k8s/overlays/dev
kubectl apply -k k8s/overlays/dev
```

**Stop everything:**
```powershell
minikube stop
```

**Clean up:**
```powershell
minikube delete
```

---

## Files Created

1. `fix-docker.ps1` - Fixes Docker Desktop
2. `deploy-to-minikube.ps1` - Deploys to Kubernetes
3. `deploy-to-minikube.sh` - Bash version (for Git Bash)
4. `DEPLOYMENT-STATUS.md` - Detailed status
5. `DEPLOYMENT-SUMMARY.md` - Complete guide
6. `START-HERE.md` - This file

---

## Support

If you encounter any issues:

1. Check the error message
2. Look in the Troubleshooting section above
3. Check Docker Desktop logs: Settings → Troubleshoot → View logs
4. Check minikube logs: `minikube logs`
5. Check pod logs: `kubectl logs <pod-name> -n todo-app`

---

## What's Already Done

✅ Minikube configuration
✅ Kubernetes manifests (k8s/)
✅ Backend Docker image built
✅ Frontend Dockerfile fixed
✅ Deployment scripts created
✅ Documentation complete

**Only Docker Desktop needs to be fixed, then everything will deploy automatically.**
