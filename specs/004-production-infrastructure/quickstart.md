# Quickstart: Deploying Evolution of Todo to Kubernetes

**Feature**: Production Infrastructure and Kubernetes Deployment
**Date**: 2026-02-08
**Purpose**: Step-by-step guide for deploying the application to Kubernetes

## Prerequisites

Before you begin, ensure you have:

- **Kubernetes Cluster**: minikube (local), EKS, GKE, AKS, or self-hosted
- **kubectl**: Kubernetes CLI tool installed and configured
- **Docker**: For building container images
- **Container Registry**: Docker Hub, ECR, GCR, or private registry
- **Database**: Neon PostgreSQL accessible from cluster
- **API Keys**: OpenAI API key for AI agent service

## Quick Start (5 Minutes)

### 1. Clone Repository

```bash
git clone <repository-url>
cd phase-04
```

### 2. Build Docker Images

```bash
# Build backend
cd backend
docker build -t todo-backend:v1.0.0 .

# Build frontend
cd ../frontend
docker build -t todo-frontend:v1.0.0 .
```

### 3. Push to Registry

```bash
# Tag for your registry
docker tag todo-backend:v1.0.0 your-registry/todo-backend:v1.0.0
docker tag todo-frontend:v1.0.0 your-registry/todo-frontend:v1.0.0

# Push images
docker push your-registry/todo-backend:v1.0.0
docker push your-registry/todo-frontend:v1.0.0
```

### 4. Create Kubernetes Secrets

```bash
# Create namespace (optional)
kubectl create namespace todo-app

# Create secrets
kubectl create secret generic app-secrets \
  --from-literal=DATABASE_URL='postgresql://user:password@host:5432/database' \
  --from-literal=OPENAI_API_KEY='sk-your-api-key' \
  -n todo-app
```

### 5. Deploy to Kubernetes

```bash
# Apply ConfigMap
kubectl apply -f k8s/overlays/dev/configmap.yaml -n todo-app

# Apply base resources
kubectl apply -f k8s/base/ -n todo-app
```

### 6. Verify Deployment

```bash
# Check pods
kubectl get pods -n todo-app

# Check services
kubectl get services -n todo-app

# Get frontend URL (LoadBalancer)
kubectl get service frontend-service -n todo-app
```

## Detailed Deployment Guide

### Step 1: Prepare Environment

#### 1.1 Verify Kubernetes Cluster

```bash
# Check cluster connection
kubectl cluster-info

# Check available nodes
kubectl get nodes

# Check resource availability
kubectl top nodes
```

#### 1.2 Create Namespace (Optional)

```bash
# Create dedicated namespace
kubectl create namespace todo-app

# Set as default namespace
kubectl config set-context --current --namespace=todo-app
```

### Step 2: Build Container Images

#### 2.1 Backend Image

```bash
cd backend

# Build image
docker build -t todo-backend:v1.0.0 .

# Test locally
docker run -p 8000:8000 \
  -e DATABASE_URL='postgresql://...' \
  -e LOG_LEVEL='info' \
  todo-backend:v1.0.0

# Verify health endpoint
curl http://localhost:8000/health
```

#### 2.2 Frontend Image

```bash
cd frontend

# Build image
docker build -t todo-frontend:v1.0.0 .

# Test locally
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL='http://localhost:8000' \
  todo-frontend:v1.0.0

# Verify health endpoint
curl http://localhost:3000/api/health
```

### Step 3: Push Images to Registry

#### 3.1 Docker Hub

```bash
# Login
docker login

# Tag images
docker tag todo-backend:v1.0.0 username/todo-backend:v1.0.0
docker tag todo-frontend:v1.0.0 username/todo-frontend:v1.0.0

# Push images
docker push username/todo-backend:v1.0.0
docker push username/todo-frontend:v1.0.0
```

#### 3.2 AWS ECR

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Tag images
docker tag todo-backend:v1.0.0 <account-id>.dkr.ecr.us-east-1.amazonaws.com/todo-backend:v1.0.0
docker tag todo-frontend:v1.0.0 <account-id>.dkr.ecr.us-east-1.amazonaws.com/todo-frontend:v1.0.0

# Push images
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/todo-backend:v1.0.0
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/todo-frontend:v1.0.0
```

### Step 4: Configure Kubernetes Resources

#### 4.1 Update Image References

Edit `k8s/base/backend-deployment.yaml`:
```yaml
spec:
  template:
    spec:
      containers:
      - name: backend
        image: your-registry/todo-backend:v1.0.0  # Update this
```

Edit `k8s/base/frontend-deployment.yaml`:
```yaml
spec:
  template:
    spec:
      containers:
      - name: frontend
        image: your-registry/todo-frontend:v1.0.0  # Update this
```

#### 4.2 Create ConfigMap

Edit `k8s/overlays/dev/configmap.yaml`:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  LOG_LEVEL: "debug"
  BACKEND_API_URL: "http://backend-service:8000"
  CORS_ORIGINS: "http://localhost:3000"
```

Apply ConfigMap:
```bash
kubectl apply -f k8s/overlays/dev/configmap.yaml
```

#### 4.3 Create Secrets

**Option 1: From Literals**
```bash
kubectl create secret generic app-secrets \
  --from-literal=DATABASE_URL='postgresql://user:pass@host:5432/db' \
  --from-literal=OPENAI_API_KEY='sk-...'
```

**Option 2: From File**
```bash
# Create .env file (DO NOT COMMIT)
cat > .env.production <<EOF
DATABASE_URL=postgresql://user:pass@host:5432/db
OPENAI_API_KEY=sk-...
EOF

# Create secret from file
kubectl create secret generic app-secrets --from-env-file=.env.production

# Delete .env file
rm .env.production
```

**Option 3: From YAML (for staging/prod)**
```bash
# Base64 encode values
echo -n 'postgresql://user:pass@host:5432/db' | base64
echo -n 'sk-...' | base64

# Create secrets.yaml (DO NOT COMMIT)
cat > k8s/overlays/dev/secrets.yaml <<EOF
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
type: Opaque
data:
  DATABASE_URL: <base64-encoded-value>
  OPENAI_API_KEY: <base64-encoded-value>
EOF

# Apply secret
kubectl apply -f k8s/overlays/dev/secrets.yaml
```

### Step 5: Deploy Application

#### 5.1 Apply Base Resources

```bash
# Deploy backend
kubectl apply -f k8s/base/backend-deployment.yaml
kubectl apply -f k8s/base/backend-service.yaml

# Deploy frontend
kubectl apply -f k8s/base/frontend-deployment.yaml
kubectl apply -f k8s/base/frontend-service.yaml
```

#### 5.2 Verify Deployment

```bash
# Check deployment status
kubectl get deployments

# Check pod status
kubectl get pods

# Check service status
kubectl get services

# Describe pod for details
kubectl describe pod <pod-name>
```

### Step 6: Access Application

#### 6.1 Get Frontend URL

**For LoadBalancer (cloud)**:
```bash
kubectl get service frontend-service
# Note the EXTERNAL-IP
```

**For NodePort (minikube)**:
```bash
minikube service frontend-service --url
```

**For Port Forward (local testing)**:
```bash
kubectl port-forward service/frontend-service 3000:80
# Access at http://localhost:3000
```

#### 6.2 Test Application

```bash
# Test frontend
curl http://<frontend-url>/api/health

# Test backend (from within cluster)
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -- \
  curl http://backend-service:8000/health
```

## Scaling

### Manual Scaling

```bash
# Scale backend to 3 replicas
kubectl scale deployment backend --replicas=3

# Scale frontend to 2 replicas
kubectl scale deployment frontend --replicas=2

# Verify scaling
kubectl get pods
```

### Auto-Scaling (Future Phase)

```bash
# Create HPA (Horizontal Pod Autoscaler)
kubectl autoscale deployment backend \
  --cpu-percent=70 \
  --min=2 \
  --max=10
```

## Monitoring

### View Logs

```bash
# Backend logs
kubectl logs -f deployment/backend

# Frontend logs
kubectl logs -f deployment/frontend

# Logs from specific pod
kubectl logs -f <pod-name>

# Logs from all pods with label
kubectl logs -f -l app=backend
```

### Check Resource Usage

```bash
# Pod resource usage
kubectl top pods

# Node resource usage
kubectl top nodes
```

### Check Events

```bash
# Recent events
kubectl get events --sort-by=.metadata.creationTimestamp

# Events for specific pod
kubectl describe pod <pod-name>
```

## Troubleshooting

### Pods Not Starting

**Check pod status**:
```bash
kubectl get pods
kubectl describe pod <pod-name>
```

**Common issues**:
- Image pull errors: Check image name and registry credentials
- CrashLoopBackOff: Check logs with `kubectl logs <pod-name>`
- Pending: Check resource availability with `kubectl describe pod <pod-name>`

### Service Not Accessible

**Check service endpoints**:
```bash
kubectl get endpoints
```

**Check if pods are ready**:
```bash
kubectl get pods
# Look for READY column (should be 1/1)
```

**Test service from within cluster**:
```bash
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -- \
  curl http://backend-service:8000/health
```

### Database Connection Issues

**Verify secrets**:
```bash
kubectl get secrets
kubectl describe secret app-secrets
```

**Check environment variables in pod**:
```bash
kubectl exec <pod-name> -- env | grep DATABASE
```

**Test database connectivity**:
```bash
kubectl exec -it <backend-pod> -- bash
# Inside pod:
python -c "import os; print(os.getenv('DATABASE_URL'))"
```

### Health Check Failures

**Check health endpoints**:
```bash
kubectl exec -it <pod-name> -- curl http://localhost:8000/health
kubectl exec -it <pod-name> -- curl http://localhost:8000/ready
```

**View probe configuration**:
```bash
kubectl describe pod <pod-name>
# Look for Liveness and Readiness sections
```

## Rolling Updates

### Update Image Version

```bash
# Update backend image
kubectl set image deployment/backend backend=your-registry/todo-backend:v1.1.0

# Check rollout status
kubectl rollout status deployment/backend

# View rollout history
kubectl rollout history deployment/backend
```

### Rollback Deployment

```bash
# Rollback to previous version
kubectl rollout undo deployment/backend

# Rollback to specific revision
kubectl rollout undo deployment/backend --to-revision=2
```

## Cleanup

### Delete Application

```bash
# Delete all resources
kubectl delete -f k8s/base/
kubectl delete -f k8s/overlays/dev/

# Delete secrets
kubectl delete secret app-secrets

# Delete namespace (if created)
kubectl delete namespace todo-app
```

## Environment-Specific Deployments

### Development

```bash
kubectl apply -f k8s/overlays/dev/configmap.yaml
kubectl apply -f k8s/overlays/dev/secrets.yaml
kubectl apply -f k8s/base/
```

### Staging

```bash
kubectl apply -f k8s/overlays/staging/configmap.yaml
kubectl apply -f k8s/overlays/staging/secrets.yaml
kubectl apply -f k8s/base/
```

### Production

```bash
kubectl apply -f k8s/overlays/prod/configmap.yaml
kubectl apply -f k8s/overlays/prod/secrets.yaml
kubectl apply -f k8s/base/
```

## Next Steps

1. **Set up monitoring**: Implement Prometheus/Grafana (future phase)
2. **Configure Ingress**: Add Ingress controller for better routing (future phase)
3. **Implement CI/CD**: Automate build and deployment (future phase)
4. **Add auto-scaling**: Configure HPA based on metrics (future phase)
5. **Implement backup**: Set up database backup strategy

## Support

For detailed technical information, see:
- `specs/004-production-infrastructure/plan.md` - Technical architecture
- `specs/004-production-infrastructure/data-model.md` - Resource definitions
- `k8s/README.md` - Kubernetes deployment guide
