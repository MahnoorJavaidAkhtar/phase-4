# Kubernetes Deployment Guide

This directory contains Kubernetes manifests for deploying the Evolution of Todo application.

## Directory Structure

```
k8s/
├── base/                    # Base Kubernetes resources
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── frontend-deployment.yaml
│   └── frontend-service.yaml
├── overlays/                # Environment-specific configurations
│   ├── dev/                 # Development environment
│   │   ├── configmap.yaml
│   │   └── secrets.yaml
│   ├── staging/             # Staging environment
│   │   ├── configmap.yaml
│   │   └── secrets.yaml
│   └── prod/                # Production environment
│       ├── configmap.yaml
│       └── secrets.yaml
└── README.md                # This file
```

## Prerequisites

- Kubernetes cluster (minikube, EKS, GKE, AKS, or self-hosted)
- kubectl CLI tool installed and configured
- Docker images built and pushed to a container registry
- Database (Neon PostgreSQL) accessible from the cluster

## Quick Start

### 1. Build Docker Images

```bash
# Build backend image
cd backend
docker build -t todo-backend:v1.0.0 .

# Build frontend image
cd ../frontend
docker build -t todo-frontend:v1.0.0 .
```

### 2. Push Images to Registry

```bash
# Tag and push to your registry
docker tag todo-backend:v1.0.0 your-registry/todo-backend:v1.0.0
docker push your-registry/todo-backend:v1.0.0

docker tag todo-frontend:v1.0.0 your-registry/todo-frontend:v1.0.0
docker push your-registry/todo-frontend:v1.0.0
```

### 3. Create Secrets

```bash
# Create secrets for your environment (example for dev)
kubectl create secret generic app-secrets \
  --from-literal=DATABASE_URL='postgresql://user:pass@host:5432/db' \
  --from-literal=OPENAI_API_KEY='your-api-key' \
  -n dev
```

### 4. Deploy to Kubernetes

```bash
# Apply base resources
kubectl apply -f k8s/base/

# Apply environment-specific configuration (example: dev)
kubectl apply -f k8s/overlays/dev/
```

### 5. Verify Deployment

```bash
# Check pod status
kubectl get pods

# Check service status
kubectl get services

# View logs
kubectl logs -f deployment/backend
kubectl logs -f deployment/frontend
```

## Scaling

Scale services horizontally:

```bash
# Scale backend to 3 replicas
kubectl scale deployment backend --replicas=3

# Scale frontend to 2 replicas
kubectl scale deployment frontend --replicas=2
```

## Health Checks

All services expose health check endpoints:

- **Backend**: `GET /health` (liveness), `GET /ready` (readiness)
- **Frontend**: `GET /health` (liveness and readiness)

## Troubleshooting

### Pods not starting

```bash
# Describe pod to see events
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>
```

### Service not accessible

```bash
# Check service endpoints
kubectl get endpoints

# Check if pods are ready
kubectl get pods
```

### Database connection issues

```bash
# Verify secrets are created
kubectl get secrets

# Check environment variables in pod
kubectl exec <pod-name> -- env | grep DATABASE
```

## Environment Configuration

Each environment (dev/staging/prod) has its own ConfigMap and Secret:

- **ConfigMap**: Non-sensitive configuration (API URLs, log levels, timeouts)
- **Secret**: Sensitive configuration (database credentials, API keys)

## Rolling Updates

Update deployment with zero downtime:

```bash
# Update image version
kubectl set image deployment/backend backend=your-registry/todo-backend:v1.1.0

# Check rollout status
kubectl rollout status deployment/backend

# Rollback if needed
kubectl rollout undo deployment/backend
```

## Resource Management

Services are configured with resource requests and limits:

- **Backend**: 200m CPU / 512Mi memory (request), 1 CPU / 1Gi (limit)
- **Frontend**: 100m CPU / 256Mi memory (request), 500m CPU / 512Mi (limit)

Adjust these values based on your workload requirements.

## Security

- Secrets are stored in Kubernetes Secrets (base64 encoded)
- Never commit actual secrets to version control
- Use `.gitignore` to exclude `secrets.yaml` files
- Consider using external secret management (Vault, AWS Secrets Manager) for production

## Support

For detailed deployment instructions, see `specs/004-production-infrastructure/quickstart.md`
