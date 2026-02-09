# Research: Docker and Kubernetes Best Practices

**Feature**: Production Infrastructure and Kubernetes Deployment
**Date**: 2026-02-08
**Purpose**: Document research findings for Docker containerization and Kubernetes deployment

## 1. Docker Base Image Selection

### Python Services (Backend, MCP Server, Agent Service)

**Selected Base Image**: `python:3.11-slim`

**Rationale**:
- **Size**: ~120MB base (vs ~900MB for full python:3.11, ~50MB for alpine)
- **Compatibility**: Full glibc support, no musl compatibility issues
- **Security**: Debian-based with regular security updates
- **Performance**: Native compiled packages work without modification
- **Debugging**: Standard tools available (bash, ps, etc.)

**Alternatives Considered**:
- `python:3.11-alpine`: Smaller (~50MB) but musl libc causes compatibility issues with many Python packages (numpy, pandas, psycopg2). Requires compilation from source, increasing build time.
- `distroless/python3`: Most secure (~50MB) but extremely difficult to debug (no shell, no package manager). Better for production after thorough testing.
- `python:3.11` (full): Too large (~900MB), includes unnecessary development tools

**Decision**: Use `python:3.11-slim` for balance of size, compatibility, and debuggability.

### Frontend (Next.js)

**Selected Base Image**: `node:18-alpine`

**Rationale**:
- **Size**: ~170MB (vs ~900MB for node:18-bullseye)
- **Compatibility**: Node.js works well with musl libc (unlike Python)
- **Security**: Alpine Linux with minimal attack surface
- **Performance**: Fast startup, low memory footprint
- **Build Efficiency**: Multi-stage builds reduce final image to ~200MB

**Alternatives Considered**:
- `node:18-bullseye`: Full Debian-based image (~900MB), too large for frontend
- `node:18-slim`: Debian-based slim (~200MB), good alternative but Alpine is smaller
- `nginx:alpine` for serving: Considered for static export, but Next.js server mode provides better performance

**Decision**: Use `node:18-alpine` for both build and runtime stages.

## 2. Multi-Stage Build Patterns

### Python Services Pattern

```dockerfile
# Stage 1: Build dependencies
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY . .
ENV PATH=/root/.local/bin:$PATH
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Benefits**:
- Separates build-time dependencies from runtime
- Reduces final image size by ~30%
- Faster rebuilds (cached dependency layer)

### Frontend Pattern

```dockerfile
# Stage 1: Build
FROM node:18-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

# Stage 2: Runtime
FROM node:18-alpine
WORKDIR /app
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/public ./public
CMD ["npm", "start"]
```

**Benefits**:
- Excludes development dependencies from final image
- Reduces image size by ~40%
- Only includes built artifacts and production dependencies

## 3. Kubernetes Resource Management

### Resource Requests and Limits

**Backend API**:
- **Requests**: CPU 200m, Memory 512Mi (guaranteed resources for scheduling)
- **Limits**: CPU 1000m (1 core), Memory 1Gi (prevent runaway processes)
- **Rationale**: FastAPI + database connections + MCP client requires moderate resources

**MCP Server**:
- **Requests**: CPU 100m, Memory 256Mi
- **Limits**: CPU 500m, Memory 512Mi
- **Rationale**: Lightweight tool execution, lower resource requirements

**Agent Service**:
- **Requests**: CPU 200m, Memory 512Mi
- **Limits**: CPU 1000m, Memory 1Gi
- **Rationale**: AI processing and OpenAI API calls require moderate resources

**Frontend**:
- **Requests**: CPU 100m, Memory 256Mi
- **Limits**: CPU 500m, Memory 512Mi
- **Rationale**: Next.js SSR requires moderate resources, but mostly I/O bound

### Best Practices

1. **Set both requests and limits**: Prevents resource starvation and runaway processes
2. **Requests < Limits**: Allows bursting for peak load
3. **Monitor and adjust**: Start conservative, increase based on actual usage
4. **QoS Classes**: Our configuration provides "Burstable" QoS (requests < limits)

## 4. Health Check Patterns

### Liveness Probe (Detects Deadlocks)

**Configuration**:
- **Initial Delay**: 30s (allow application startup)
- **Period**: 10s (check every 10 seconds)
- **Timeout**: 5s (fail if no response in 5s)
- **Failure Threshold**: 3 (restart after 3 consecutive failures)

**Implementation**:
```python
@app.get("/health")
async def health_check():
    """Liveness probe - checks if service is alive."""
    return {"status": "healthy"}
```

**Purpose**: Detects if application is deadlocked or unresponsive. Kubernetes restarts pod if liveness fails.

### Readiness Probe (Detects Unready State)

**Configuration**:
- **Initial Delay**: 10s (shorter than liveness)
- **Period**: 5s (check more frequently)
- **Timeout**: 3s (shorter timeout)
- **Failure Threshold**: 2 (remove from service after 2 failures)

**Implementation**:
```python
@app.get("/ready")
async def readiness_check():
    """Readiness probe - checks if service can handle traffic."""
    try:
        # Check database connectivity
        await database.execute("SELECT 1")
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail="Database unavailable")
```

**Purpose**: Detects if application is ready to handle traffic. Kubernetes removes pod from service endpoints if readiness fails.

### Best Practices

1. **Liveness = Simple**: Just check if process is alive (avoid expensive checks)
2. **Readiness = Dependencies**: Check database, external services, etc.
3. **Different Thresholds**: Readiness fails faster (2 vs 3) to quickly remove unhealthy pods
4. **Graceful Degradation**: Return 503 for readiness failures, not 500

## 5. Database Connection Pooling

### Configuration

**Pool Size per Replica**: 10 connections
- **Min Connections**: 2 (keep warm connections)
- **Max Connections**: 10 (prevent exhaustion)
- **Idle Timeout**: 300s (5 minutes)
- **Max Lifetime**: 1800s (30 minutes, prevent stale connections)

**Total Connection Calculation**:
- Backend: 10 replicas × 10 connections = 100 connections
- MCP Server: 5 replicas × 10 connections = 50 connections
- **Total**: 150 connections (well within PostgreSQL default limit of 100-200)

### SQLAlchemy Configuration

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    os.getenv("DATABASE_URL"),
    poolclass=QueuePool,
    pool_size=10,          # Max connections in pool
    max_overflow=0,        # No overflow (strict limit)
    pool_pre_ping=True,    # Verify connection before use
    pool_recycle=1800,     # Recycle connections after 30 min
    echo=False             # Disable SQL logging in production
)
```

### Best Practices

1. **Pool Pre-Ping**: Verify connections before use (handles database restarts)
2. **Pool Recycle**: Prevent stale connections (important for long-running services)
3. **No Overflow**: Strict connection limit prevents database overload
4. **Monitor Pool Usage**: Track pool exhaustion in logs/metrics

## 6. Environment Configuration Strategies

### ConfigMap (Non-Sensitive)

**Use Cases**:
- API URLs (BACKEND_API_URL, MCP_SERVER_URL)
- Log levels (LOG_LEVEL: debug, info, error)
- Feature flags (ENABLE_RATE_LIMITING: true)
- Timeouts (REQUEST_TIMEOUT: 30)

**Example**:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  LOG_LEVEL: "info"
  BACKEND_API_URL: "http://backend-service:8000"
  MCP_SERVER_URL: "http://mcp-service:8001"
  REQUEST_TIMEOUT: "30"
```

### Secret (Sensitive)

**Use Cases**:
- Database credentials (DATABASE_URL)
- API keys (OPENAI_API_KEY)
- Encryption keys
- TLS certificates

**Example**:
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
type: Opaque
data:
  DATABASE_URL: <base64-encoded>
  OPENAI_API_KEY: <base64-encoded>
```

**Security Best Practices**:
1. **Never commit secrets**: Use `.gitignore` for `secrets.yaml`
2. **Base64 encoding**: Required by Kubernetes (not encryption!)
3. **RBAC**: Restrict secret access to specific service accounts
4. **External Secret Management**: Consider Vault, AWS Secrets Manager for production
5. **Rotation**: Implement secret rotation policies

### Environment-Specific Configuration

**Development**:
- Verbose logging (LOG_LEVEL=debug)
- Lower resource limits
- Test database
- Relaxed security

**Staging**:
- Production-like resources
- Info logging (LOG_LEVEL=info)
- Staging database
- Production security settings

**Production**:
- Error-only logging (LOG_LEVEL=error)
- Full resource allocation
- Production database
- Strict security
- High availability (multiple replicas)

## 7. Security Best Practices

### Container Security

1. **Non-Root User**: Run containers as non-root user
   ```dockerfile
   RUN useradd -m -u 1000 appuser
   USER appuser
   ```

2. **Read-Only Filesystem**: Mount root filesystem as read-only
   ```yaml
   securityContext:
     readOnlyRootFilesystem: true
   ```

3. **Drop Capabilities**: Remove unnecessary Linux capabilities
   ```yaml
   securityContext:
     capabilities:
       drop: ["ALL"]
   ```

4. **No Privileged Mode**: Never use `privileged: true`

### Image Security

1. **Scan Images**: Use Trivy, Clair, or Snyk for vulnerability scanning
2. **Minimal Base Images**: Use slim/alpine variants
3. **Regular Updates**: Rebuild images monthly for security patches
4. **Signed Images**: Use Docker Content Trust or Cosign

### Network Security

1. **Network Policies**: Restrict pod-to-pod communication (future phase)
2. **TLS**: Use TLS for external communication (future phase)
3. **Service Mesh**: Consider Istio for mTLS (future phase)

## 8. Graceful Shutdown

### Signal Handling

**SIGTERM Handling**:
```python
import signal
import sys

def graceful_shutdown(signum, frame):
    logger.info("Received SIGTERM, shutting down gracefully...")
    # Stop accepting new requests
    # Complete in-flight requests
    # Close database connections
    sys.exit(0)

signal.signal(signal.SIGTERM, graceful_shutdown)
```

**Kubernetes Grace Period**: 30 seconds (default)
- Application receives SIGTERM
- Application stops accepting new requests
- Application completes in-flight requests (up to 30s)
- Kubernetes sends SIGKILL if not terminated

### Best Practices

1. **Handle SIGTERM**: Always implement graceful shutdown
2. **Quick Shutdown**: Complete within grace period (30s)
3. **Health Check Coordination**: Fail readiness probe immediately on shutdown
4. **Connection Draining**: Close connections gracefully

## 9. Logging Best Practices

### Structured Logging

**Format**: JSON for machine parsing
```python
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "timestamp": record.created,
            "level": record.levelname,
            "message": record.getMessage(),
            "service": "backend",
            "pod": os.getenv("HOSTNAME")
        })
```

### Log Levels

- **DEBUG**: Development only (verbose)
- **INFO**: Normal operations (default for staging)
- **WARNING**: Unexpected but handled
- **ERROR**: Errors requiring attention (default for production)
- **CRITICAL**: System failures

### Best Practices

1. **Log to stdout/stderr**: Kubernetes captures container logs
2. **Structured format**: JSON for log aggregation
3. **Include context**: Request ID, user ID, pod name
4. **Avoid sensitive data**: Never log passwords, tokens, PII

## 10. Rolling Update Strategy

### Configuration

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxUnavailable: 25%  # Max 25% pods down during update
    maxSurge: 25%        # Max 25% extra pods during update
```

### Update Process

1. Kubernetes creates new pods with new image
2. Waits for new pods to pass readiness probe
3. Terminates old pods (sends SIGTERM)
4. Repeats until all pods updated

### Best Practices

1. **Readiness Probes**: Essential for zero-downtime updates
2. **Graceful Shutdown**: Handle SIGTERM properly
3. **Database Migrations**: Run before deployment, ensure backward compatibility
4. **Rollback Plan**: Use `kubectl rollout undo` if issues detected

## Summary

**Key Decisions**:
1. **Base Images**: python:3.11-slim (Python), node:18-alpine (Frontend)
2. **Resource Allocation**: Conservative requests, 2x limits for bursting
3. **Health Checks**: Simple liveness, dependency-checking readiness
4. **Connection Pooling**: 10 connections per replica, pre-ping enabled
5. **Configuration**: ConfigMaps for non-sensitive, Secrets for sensitive
6. **Security**: Non-root users, read-only filesystem, capability dropping
7. **Logging**: Structured JSON to stdout/stderr
8. **Updates**: Rolling updates with 25% max unavailable

**Next Steps**:
1. Create Kubernetes resource definitions (data-model.md)
2. Define health check API contracts
3. Implement Dockerfiles with multi-stage builds
4. Create Kubernetes manifests
5. Test deployment and scaling
