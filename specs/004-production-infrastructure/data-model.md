# Data Model: Kubernetes Resource Definitions

**Feature**: Production Infrastructure and Kubernetes Deployment
**Date**: 2026-02-08
**Purpose**: Define all Kubernetes resources and their specifications

## Overview

This document defines the Kubernetes resources required to deploy the Evolution of Todo application. All resources follow Kubernetes best practices for production deployments.

## Resource Summary

| Resource Type | Name | Purpose | Replicas |
|--------------|------|---------|----------|
| Deployment | backend | Backend API service | 2 (scalable to 10) |
| Service | backend-service | Backend load balancer | - |
| Deployment | frontend | Frontend Next.js app | 2 (scalable to 5) |
| Service | frontend-service | Frontend load balancer | - |
| ConfigMap | app-config | Non-sensitive configuration | - |
| Secret | app-secrets | Sensitive credentials | - |

## 1. Backend Deployment

### Specification

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  labels:
    app: backend
    tier: api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: backend
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 25%
      maxSurge: 25%
  template:
    metadata:
      labels:
        app: backend
        tier: api
    spec:
      containers:
      - name: backend
        image: todo-backend:v1.0.0
        ports:
        - containerPort: 8000
          name: http
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: DATABASE_URL
        - name: LOG_LEVEL
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: LOG_LEVEL
        - name: CORS_ORIGINS
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: CORS_ORIGINS
        resources:
          requests:
            cpu: 200m
            memory: 512Mi
          limits:
            cpu: 1000m
            memory: 1Gi
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 2
        securityContext:
          runAsNonRoot: true
          runAsUser: 1000
          allowPrivilegeEscalation: false
          capabilities:
            drop:
            - ALL
```

### Resource Allocation

- **CPU Request**: 200m (0.2 cores) - Guaranteed CPU for scheduling
- **CPU Limit**: 1000m (1 core) - Maximum CPU usage
- **Memory Request**: 512Mi - Guaranteed memory for scheduling
- **Memory Limit**: 1Gi - Maximum memory (OOMKilled if exceeded)

### Scaling Parameters

- **Default Replicas**: 2 (high availability)
- **Minimum Replicas**: 1 (development)
- **Maximum Replicas**: 10 (production peak load)
- **Scaling Strategy**: Manual (HPA in future phase)

### Health Checks

- **Liveness Probe**: `/health` endpoint, 30s initial delay, 10s period
- **Readiness Probe**: `/ready` endpoint, 10s initial delay, 5s period
- **Purpose**: Automatic restart on failure, traffic removal when not ready

## 2. Backend Service

### Specification

```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-service
  labels:
    app: backend
spec:
  type: ClusterIP
  selector:
    app: backend
  ports:
  - port: 8000
    targetPort: 8000
    protocol: TCP
    name: http
  sessionAffinity: None
```

### Service Configuration

- **Type**: ClusterIP (internal only, accessed via frontend)
- **Port**: 8000 (HTTP)
- **Selector**: Routes to pods with label `app: backend`
- **Session Affinity**: None (stateless, round-robin load balancing)
- **DNS Name**: `backend-service.default.svc.cluster.local`

### Load Balancing

- **Algorithm**: Round-robin (Kubernetes default)
- **Health Check**: Only routes to pods passing readiness probe
- **Connection**: New connection per request (HTTP/1.1 keep-alive supported)

## 3. Frontend Deployment

### Specification

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  labels:
    app: frontend
    tier: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 25%
      maxSurge: 25%
  template:
    metadata:
      labels:
        app: frontend
        tier: web
    spec:
      containers:
      - name: frontend
        image: todo-frontend:v1.0.0
        ports:
        - containerPort: 3000
          name: http
        env:
        - name: NEXT_PUBLIC_API_URL
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: BACKEND_API_URL
        - name: LOG_LEVEL
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: LOG_LEVEL
        resources:
          requests:
            cpu: 100m
            memory: 256Mi
          limits:
            cpu: 500m
            memory: 512Mi
        livenessProbe:
          httpGet:
            path: /api/health
            port: 3000
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /api/health
            port: 3000
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 2
        securityContext:
          runAsNonRoot: true
          runAsUser: 1000
          allowPrivilegeEscalation: false
          capabilities:
            drop:
            - ALL
```

### Resource Allocation

- **CPU Request**: 100m (0.1 cores) - Lower than backend (mostly I/O)
- **CPU Limit**: 500m (0.5 cores) - Sufficient for Next.js SSR
- **Memory Request**: 256Mi - Next.js runtime memory
- **Memory Limit**: 512Mi - Prevent memory leaks

### Scaling Parameters

- **Default Replicas**: 2 (high availability)
- **Minimum Replicas**: 1 (development)
- **Maximum Replicas**: 5 (production peak load)
- **Scaling Strategy**: Manual (HPA in future phase)

## 4. Frontend Service

### Specification

```yaml
apiVersion: v1
kind: Service
metadata:
  name: frontend-service
  labels:
    app: frontend
spec:
  type: LoadBalancer
  selector:
    app: frontend
  ports:
  - port: 80
    targetPort: 3000
    protocol: TCP
    name: http
  sessionAffinity: None
```

### Service Configuration

- **Type**: LoadBalancer (external access for users)
- **Port**: 80 (HTTP, standard web port)
- **Target Port**: 3000 (Next.js default port)
- **Selector**: Routes to pods with label `app: frontend`
- **Session Affinity**: None (stateless)
- **External IP**: Assigned by cloud provider or minikube

### Alternative Configurations

**For Local Development (minikube)**:
```yaml
type: NodePort
ports:
- port: 3000
  targetPort: 3000
  nodePort: 30000  # Access via http://minikube-ip:30000
```

**For Production with Ingress (future phase)**:
```yaml
type: ClusterIP  # Internal only, accessed via Ingress
```

## 5. ConfigMap (Non-Sensitive Configuration)

### Specification

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  LOG_LEVEL: "info"
  BACKEND_API_URL: "http://backend-service:8000"
  CORS_ORIGINS: "http://localhost:3000,http://frontend-service"
  REQUEST_TIMEOUT: "30"
  RATE_LIMIT: "100/minute"
```

### Configuration Parameters

| Key | Value | Purpose |
|-----|-------|---------|
| LOG_LEVEL | info | Logging verbosity (debug/info/error) |
| BACKEND_API_URL | http://backend-service:8000 | Backend service endpoint |
| CORS_ORIGINS | http://localhost:3000,... | Allowed CORS origins |
| REQUEST_TIMEOUT | 30 | HTTP request timeout (seconds) |
| RATE_LIMIT | 100/minute | API rate limiting |

### Environment-Specific Values

**Development**:
- LOG_LEVEL: "debug"
- CORS_ORIGINS: "http://localhost:3000"

**Staging**:
- LOG_LEVEL: "info"
- CORS_ORIGINS: "https://staging.example.com"

**Production**:
- LOG_LEVEL: "error"
- CORS_ORIGINS: "https://app.example.com"

## 6. Secret (Sensitive Configuration)

### Specification

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
type: Opaque
data:
  DATABASE_URL: <base64-encoded-value>
  OPENAI_API_KEY: <base64-encoded-value>
```

### Secret Parameters

| Key | Purpose | Example Format |
|-----|---------|----------------|
| DATABASE_URL | PostgreSQL connection string | postgresql://user:pass@host:5432/db |
| OPENAI_API_KEY | OpenAI API authentication | sk-... |

### Security Considerations

1. **Base64 Encoding**: Required by Kubernetes (not encryption!)
2. **Never Commit**: Add `secrets.yaml` to `.gitignore`
3. **RBAC**: Restrict access to specific service accounts
4. **Rotation**: Implement regular secret rotation
5. **External Management**: Consider Vault, AWS Secrets Manager for production

### Creating Secrets

```bash
# Create secret from literals
kubectl create secret generic app-secrets \
  --from-literal=DATABASE_URL='postgresql://user:pass@host:5432/db' \
  --from-literal=OPENAI_API_KEY='sk-...'

# Create secret from file
kubectl create secret generic app-secrets \
  --from-env-file=.env.production
```

## 7. Resource Relationships

### Service Discovery

```
Frontend Pod → backend-service (DNS) → Backend Pod
Backend Pod → database (external) → Neon PostgreSQL
Backend Pod → OpenAI API (external) → OpenAI
```

### Network Flow

1. **User → Frontend**: External LoadBalancer → Frontend Service → Frontend Pod
2. **Frontend → Backend**: Internal ClusterIP → Backend Service → Backend Pod
3. **Backend → Database**: External connection via DATABASE_URL
4. **Backend → OpenAI**: External HTTPS via OPENAI_API_KEY

### Configuration Injection

```
ConfigMap (app-config) → Environment Variables → Pod
Secret (app-secrets) → Environment Variables → Pod
```

## 8. Namespace Organization

### Default Namespace

For initial deployment, all resources in `default` namespace:
```bash
kubectl get all -n default
```

### Multi-Environment Namespaces (Future)

```
dev namespace:
  - backend (dev ConfigMap/Secret)
  - frontend (dev ConfigMap/Secret)

staging namespace:
  - backend (staging ConfigMap/Secret)
  - frontend (staging ConfigMap/Secret)

prod namespace:
  - backend (prod ConfigMap/Secret)
  - frontend (prod ConfigMap/Secret)
```

## 9. Resource Quotas (Future Phase)

### Namespace Resource Limits

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: compute-quota
spec:
  hard:
    requests.cpu: "10"
    requests.memory: 20Gi
    limits.cpu: "20"
    limits.memory: 40Gi
    pods: "50"
```

### Purpose

- Prevent resource exhaustion
- Enforce fair resource allocation
- Cost control in cloud environments

## 10. Persistent Volumes (Not Required)

**Note**: This application is stateless. All persistent data is stored in external PostgreSQL database (Neon). No PersistentVolumes or PersistentVolumeClaims are required.

**Future Considerations**:
- File uploads: Use object storage (S3, GCS, Azure Blob)
- Logs: Use log aggregation (ELK, Loki, CloudWatch)
- Metrics: Use monitoring systems (Prometheus, Datadog)

## Summary

### Total Resources

- **2 Deployments**: backend (2 replicas), frontend (2 replicas)
- **2 Services**: backend-service (ClusterIP), frontend-service (LoadBalancer)
- **1 ConfigMap**: app-config (non-sensitive configuration)
- **1 Secret**: app-secrets (sensitive credentials)

### Resource Totals (Default Configuration)

- **Pods**: 4 (2 backend + 2 frontend)
- **CPU Requests**: 600m (200m × 2 + 100m × 2)
- **CPU Limits**: 3000m (1000m × 2 + 500m × 2)
- **Memory Requests**: 1.5Gi (512Mi × 2 + 256Mi × 2)
- **Memory Limits**: 3Gi (1Gi × 2 + 512Mi × 2)

### Scaling Capacity

- **Maximum Pods**: 30 (10 backend + 5 frontend at max scale)
- **Maximum CPU Requests**: 10.5 cores
- **Maximum CPU Limits**: 21 cores
- **Maximum Memory Requests**: 6.4Gi
- **Maximum Memory Limits**: 12.8Gi

### Next Steps

1. Create health check API contracts
2. Implement health check endpoints in application code
3. Create Kubernetes manifest files
4. Test deployment and scaling
