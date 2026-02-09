# Kubernetes Deployment Instructions

## Status
✅ Dev overlay kustomization.yaml created at: `k8s/overlays/dev/kustomization.yaml`
✅ Kustomization validated successfully
⚠️ Kubernetes cluster not responding (requires manual intervention)

## Prerequisites

### 1. Fix Kubernetes Cluster
You need to get either Minikube or Docker Desktop Kubernetes running:

**Option A: Docker Desktop Kubernetes (Recommended)**
1. Open Docker Desktop
2. Go to Settings → Kubernetes
3. Check "Enable Kubernetes"
4. Click "Apply & Restart"
5. Wait for Kubernetes to start (green indicator)

**Option B: Minikube**
```powershell
# Restart Docker Desktop first
# Then start Minikube
minikube start
```

### 2. Verify Cluster is Running
```bash
kubectl cluster-info
kubectl get nodes
```

## Deployment Steps

### 1. Build Docker Images
First, build the frontend and backend images:

```bash
# Build backend image
docker build -t todo-backend:latest ./backend

# Build frontend image
docker build -t todo-frontend:latest ./frontend
```

### 2. Configure Secrets
Before deploying, you need to create actual secrets:

```bash
# Navigate to the dev overlay directory
cd k8s/overlays/dev

# Create secrets with actual values (replace with your values)
kubectl create secret generic app-secrets \
  --from-literal=DATABASE_URL='postgresql://user:pass@host:5432/db' \
  --from-literal=OPENAI_API_KEY='sk-your-key-here' \
  --from-literal=SECRET_KEY='your-secret-key-here' \
  --namespace=default \
  --dry-run=client -o yaml > secrets.yaml
```

Or manually edit `k8s/overlays/dev/secrets.yaml` and base64 encode your values:
```bash
echo -n 'your-value' | base64
```

### 3. Deploy to Kubernetes
```bash
# Apply the dev overlay configuration
kubectl apply -k k8s/overlays/dev

# Verify deployment
kubectl get all -n default
kubectl get pods -n default
kubectl get services -n default
```

### 4. Check Deployment Status
```bash
# Watch pods starting up
kubectl get pods -n default -w

# Check logs if there are issues
kubectl logs -n default -l app=backend
kubectl logs -n default -l app=frontend

# Describe resources for troubleshooting
kubectl describe deployment dev-backend -n default
kubectl describe deployment dev-frontend -n default
```

### 5. Access the Application

**If using Minikube:**
```bash
# Get the service URL
minikube service dev-frontend-service --url

# Or use port forwarding
kubectl port-forward service/dev-frontend-service 3000:80 -n default
```

**If using Docker Desktop:**
```bash
# Frontend will be available at:
kubectl get service dev-frontend-service -n default

# Use port forwarding
kubectl port-forward service/dev-frontend-service 3000:80 -n default
```

Then access: http://localhost:3000

## Quick Deploy Command (Once Cluster is Ready)

```bash
# One-liner to deploy everything
kubectl apply -k k8s/overlays/dev && kubectl get pods -n default -w
```

## Cleanup

To remove the deployment:
```bash
kubectl delete -k k8s/overlays/dev
```

## Troubleshooting

### Pods not starting
```bash
kubectl describe pod <pod-name> -n default
kubectl logs <pod-name> -n default
```

### Image pull errors
Make sure images are built and available:
```bash
docker images | grep todo
```

For Minikube, you may need to use Minikube's Docker daemon:
```bash
eval $(minikube docker-env)
# Then rebuild images
```

### Service not accessible
```bash
kubectl get svc -n default
kubectl describe svc dev-frontend-service -n default
```
