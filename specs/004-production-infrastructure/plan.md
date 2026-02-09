# Implementation Plan: Production Infrastructure and Kubernetes Deployment

**Branch**: `004-production-infrastructure` | **Date**: 2026-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-production-infrastructure/spec.md`

**Note**: This plan focuses on Phase IV infrastructure deployment without modifying application code or behavior.

## Summary

Transform the Evolution of Todo application (Phase III) into a production-ready, cloud-native system by containerizing all services (backend API, MCP server, AI agent service, frontend) and deploying them to Kubernetes with horizontal scalability, environment-based configuration, and automated health management. This is purely an infrastructure evolution—no application features, business logic, or AI/agent behavior will be modified.

## Technical Context

**Language/Version**: Python 3.11+ (backend, MCP server, agent), Node.js 18+ (frontend), Docker 24+, Kubernetes 1.24+
**Primary Dependencies**: Docker (containerization), Kubernetes (orchestration), kubectl (deployment tool)
**Storage**: Neon PostgreSQL (external, unchanged from Phase III)
**Testing**: Manual deployment validation, health check verification, scaling tests
**Target Platform**: Kubernetes cluster (local minikube, cloud-managed EKS/GKE/AKS, or self-hosted)
**Project Type**: Web application with microservices architecture
**Performance Goals**: Container startup <30s, health checks <100ms response, same throughput as Phase III
**Constraints**: No application code changes, stateless services only, external state storage, identical Phase III behavior
**Scale/Scope**: Support 1-10 replicas per service, 100+ concurrent users, multi-environment deployment (dev/staging/prod)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase IV Constitutional Compliance

**✅ Phase Scope Validation**:
- [x] Phase IV scope: Infrastructure and deployment only (containerization, Kubernetes, scaling)
- [x] No Phase III features (AI/agent capabilities remain unchanged)
- [x] No Phase II features (web app functionality remains unchanged)
- [x] No future phase features (no service mesh, no advanced observability platforms)

**✅ Technology Stack Compliance** (Constitution Section IV - Phase IV Matrix):
- [x] Docker for containerization (allowed in Phase IV)
- [x] Kubernetes for orchestration (allowed in Phase IV)
- [x] ConfigMaps and Secrets for configuration (allowed in Phase IV)
- [x] Health check endpoints (allowed in Phase IV)
- [x] Environment-based configuration (allowed in Phase IV)
- [x] No service mesh (Istio, Linkerd) - out of scope for Phase IV
- [x] No advanced observability platforms (Prometheus, Grafana) - out of scope for Phase IV
- [x] No CI/CD pipeline implementation - out of scope for Phase IV

**✅ Phase IV Enforcement Rules** (Constitution Section III):
- [x] No new product features or user-facing functionality
- [x] No changes to AI logic, agent behavior, or MCP integration
- [x] No modifications to application business logic
- [x] All services MUST be stateless (validated in design)
- [x] All persistence MUST remain external (database only)
- [x] Application behavior MUST remain identical to Phase III

**✅ Stateless Architecture Mandate** (Constitution Section V):
- [x] Services MUST NOT maintain session state in memory
- [x] Services MUST use external state stores (database)
- [x] Services MUST support horizontal scaling without coordination
- [x] Database connections MUST use connection pooling

**✅ Quality Standards** (Constitution Section V):
- [x] Clean architecture maintained (infrastructure layer only)
- [x] Structured logging to stdout/stderr
- [x] Explicit error handling in health checks
- [x] Observability through Kubernetes logs

**✅ Spec-Driven Development** (Constitution Section I):
- [x] Specification approved (spec.md exists and validated)
- [x] Plan follows specification requirements
- [x] Tasks will reference approved spec and plan
- [x] No feature invention beyond specification

**Status**: ✅ ALL GATES PASSED - Ready for Phase 0 research

## Project Structure

### Documentation (this feature)

```text
specs/004-production-infrastructure/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output: Docker/K8s best practices
├── data-model.md        # Phase 1 output: Kubernetes resource definitions
├── quickstart.md        # Phase 1 output: Deployment guide
├── contracts/           # Phase 1 output: Health check API contracts
│   ├── backend-health.yaml
│   ├── mcp-health.yaml
│   ├── agent-health.yaml
│   └── frontend-health.yaml
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Infrastructure Code (repository root)

```text
# Dockerfile locations (one per service)
backend/
├── Dockerfile           # Backend API containerization
├── .dockerignore
└── src/                 # Existing Phase III code (unchanged)

mcp-server/
├── Dockerfile           # MCP server containerization
├── .dockerignore
└── src/                 # Existing Phase III code (unchanged)

agent-service/
├── Dockerfile           # AI agent service containerization
├── .dockerignore
└── src/                 # Existing Phase III code (unchanged)

frontend/
├── Dockerfile           # Frontend containerization
├── .dockerignore
└── src/                 # Existing Phase III code (unchanged)

# Kubernetes manifests (new infrastructure code)
k8s/
├── base/                # Base Kubernetes resources
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── mcp-deployment.yaml
│   ├── mcp-service.yaml
│   ├── agent-deployment.yaml
│   ├── agent-service.yaml
│   ├── frontend-deployment.yaml
│   └── frontend-service.yaml
├── overlays/            # Environment-specific configurations
│   ├── dev/
│   │   ├── configmap.yaml
│   │   └── secrets.yaml
│   ├── staging/
│   │   ├── configmap.yaml
│   │   └── secrets.yaml
│   └── prod/
│       ├── configmap.yaml
│       └── secrets.yaml
└── README.md            # Deployment instructions

# Docker Compose for local testing (optional)
docker-compose.yml       # Local multi-container testing
```

**Structure Decision**: Infrastructure code is organized separately from application code. Dockerfiles live with their respective services to maintain cohesion. Kubernetes manifests are centralized in `k8s/` directory with base resources and environment-specific overlays. This structure supports the Phase IV goal of containerization and orchestration without modifying application code.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations detected. All Phase IV work complies with constitutional requirements:
- Infrastructure-only changes (no application code modifications)
- Technology choices align with Phase IV matrix
- Stateless architecture enforced
- No feature additions

---

## Phase 0: Research & Best Practices

### Research Objectives

1. **Docker Multi-Stage Build Patterns**
   - Research optimal base images for Python (backend, MCP, agent) and Node.js (frontend)
   - Investigate build/runtime separation strategies
   - Determine image size optimization techniques

2. **Kubernetes Resource Management**
   - Research appropriate CPU/memory requests and limits for each service
   - Investigate pod disruption budgets for high availability
   - Determine rolling update strategies

3. **Health Check Best Practices**
   - Research liveness vs readiness probe patterns
   - Investigate appropriate timeout and failure threshold values
   - Determine health check endpoint implementation patterns

4. **Database Connection Pooling**
   - Research connection pool sizing for multiple replicas
   - Investigate connection lifecycle management in Kubernetes
   - Determine pool configuration for stateless services

5. **Environment Configuration Patterns**
   - Research ConfigMap vs Secret usage patterns
   - Investigate environment variable injection strategies
   - Determine configuration versioning approaches

### Research Deliverables

**Output**: `research.md` containing:
- Docker base image selections with rationale
- Kubernetes resource allocation recommendations
- Health check implementation patterns
- Database connection pooling configuration
- Environment configuration strategy
- Security best practices for secrets management

---

## Phase 1: Design & Contracts

### Kubernetes Resource Definitions (data-model.md)

**Purpose**: Define all Kubernetes resources required for Phase IV deployment

**Entities** (Kubernetes Resources):

1. **Backend Deployment**
   - Replica count: 2 (default), scalable to 10
   - Resource requests: CPU 200m, Memory 512Mi
   - Resource limits: CPU 1000m, Memory 1Gi
   - Health checks: Liveness /health, Readiness /ready
   - Environment variables: DATABASE_URL, MCP_SERVER_URL, LOG_LEVEL

2. **Backend Service**
   - Type: ClusterIP
   - Port: 8000
   - Selector: app=backend
   - Purpose: Internal load balancing and service discovery

3. **MCP Server Deployment**
   - Replica count: 2 (default), scalable to 5
   - Resource requests: CPU 100m, Memory 256Mi
   - Resource limits: CPU 500m, Memory 512Mi
   - Health checks: Liveness /health, Readiness /ready
   - Environment variables: DATABASE_URL, LOG_LEVEL

4. **MCP Server Service**
   - Type: ClusterIP
   - Port: 8001
   - Selector: app=mcp-server
   - Purpose: Internal service discovery for backend

5. **Agent Service Deployment**
   - Replica count: 1 (default), scalable to 3
   - Resource requests: CPU 200m, Memory 512Mi
   - Resource limits: CPU 1000m, Memory 1Gi
   - Health checks: Liveness /health, Readiness /ready
   - Environment variables: OPENAI_API_KEY, MCP_SERVER_URL, LOG_LEVEL

6. **Agent Service Service**
   - Type: ClusterIP
   - Port: 8002
   - Selector: app=agent-service
   - Purpose: Internal service discovery

7. **Frontend Deployment**
   - Replica count: 2 (default), scalable to 5
   - Resource requests: CPU 100m, Memory 256Mi
   - Resource limits: CPU 500m, Memory 512Mi
   - Health checks: Liveness /health, Readiness /ready
   - Environment variables: BACKEND_API_URL, LOG_LEVEL

8. **Frontend Service**
   - Type: LoadBalancer (or NodePort for local)
   - Port: 3000
   - Selector: app=frontend
   - Purpose: External access to frontend

9. **ConfigMap (per environment)**
   - Non-sensitive configuration: API URLs, timeouts, log levels
   - Environment-specific values for dev/staging/prod

10. **Secret (per environment)**
    - Sensitive configuration: DATABASE_URL, OPENAI_API_KEY
    - Base64 encoded, never committed to version control

### Health Check API Contracts (contracts/)

**Purpose**: Define health check endpoints that Kubernetes will call

**Backend Health Check** (`contracts/backend-health.yaml`):
```yaml
openapi: 3.0.0
info:
  title: Backend Health Check API
  version: 1.0.0
paths:
  /health:
    get:
      summary: Liveness probe - checks if service is alive
      responses:
        '200':
          description: Service is alive
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    example: "healthy"
  /ready:
    get:
      summary: Readiness probe - checks if service can handle traffic
      responses:
        '200':
          description: Service is ready
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    example: "ready"
                  database:
                    type: string
                    example: "connected"
        '503':
          description: Service not ready (e.g., database unavailable)
```

**MCP Server Health Check** (`contracts/mcp-health.yaml`):
- Similar structure to backend
- Readiness checks database connectivity

**Agent Service Health Check** (`contracts/agent-health.yaml`):
- Similar structure to backend
- Readiness checks MCP server connectivity

**Frontend Health Check** (`contracts/frontend-health.yaml`):
- Liveness: Simple HTTP 200 response
- Readiness: Checks if static assets are served

### Deployment Quickstart (quickstart.md)

**Purpose**: Step-by-step guide for deploying Phase IV infrastructure

**Contents**:
1. Prerequisites (Docker, Kubernetes cluster, kubectl)
2. Building Docker images
3. Pushing images to registry
4. Creating Kubernetes secrets
5. Applying Kubernetes manifests
6. Verifying deployment
7. Scaling services
8. Troubleshooting common issues

---

## Phase 2: Implementation Strategy

### Containerization Approach

**Docker Image Strategy**:

1. **Backend API Dockerfile**:
   - Base image: `python:3.11-slim` (runtime)
   - Build stage: Install dependencies, copy source
   - Runtime stage: Copy only necessary files, non-root user
   - Entry point: `uvicorn` or `gunicorn` with proper signal handling
   - Health check: Built-in Docker HEALTHCHECK (optional)

2. **MCP Server Dockerfile**:
   - Base image: `python:3.11-slim`
   - Similar multi-stage build pattern
   - MCP-specific dependencies installed
   - Entry point: MCP server startup command

3. **Agent Service Dockerfile**:
   - Base image: `python:3.11-slim`
   - AI/ML dependencies (OpenAI SDK, etc.)
   - Multi-stage build to minimize image size
   - Entry point: Agent service startup

4. **Frontend Dockerfile**:
   - Build stage: `node:18-alpine` for building Next.js
   - Runtime stage: `node:18-alpine` or `nginx:alpine` for serving
   - Static asset optimization
   - Entry point: Next.js server or nginx

**Environment Variable Strategy**:
- All configuration via environment variables (12-factor app)
- No hardcoded values in images
- Secrets injected via Kubernetes Secrets
- Non-sensitive config via ConfigMaps

**Image Tagging Strategy**:
- Semantic versioning: `v1.0.0`, `v1.0.1`, etc.
- Git commit SHA for traceability: `sha-abc123`
- Environment tags: `latest`, `dev`, `staging`, `prod`
- Never use `latest` in production manifests

### Kubernetes Deployment Strategy

**Resource Allocation**:
- Start conservative, scale based on metrics
- Requests: Guaranteed resources (scheduling)
- Limits: Maximum resources (prevent runaway)
- Backend: 200m CPU / 512Mi memory (request), 1 CPU / 1Gi (limit)
- MCP: 100m CPU / 256Mi memory (request), 500m CPU / 512Mi (limit)
- Agent: 200m CPU / 512Mi memory (request), 1 CPU / 1Gi (limit)
- Frontend: 100m CPU / 256Mi memory (request), 500m CPU / 512Mi (limit)

**Health Check Configuration**:
- Liveness probe: Detects deadlocks, triggers restart
  - Initial delay: 30s (allow startup)
  - Period: 10s (check frequency)
  - Timeout: 5s
  - Failure threshold: 3 (restart after 3 failures)
- Readiness probe: Detects unready state, removes from load balancing
  - Initial delay: 10s
  - Period: 5s
  - Timeout: 3s
  - Failure threshold: 2 (remove from service after 2 failures)

**Graceful Shutdown**:
- Kubernetes sends SIGTERM to pod
- Application catches signal, stops accepting new requests
- Application completes in-flight requests (grace period: 30s)
- Kubernetes sends SIGKILL if not terminated after grace period
- Implementation: Signal handlers in application code (if not already present)

**Rolling Update Strategy**:
- Max unavailable: 25% (maintain availability)
- Max surge: 25% (control resource usage)
- Update one pod at a time for small deployments
- Wait for readiness before proceeding to next pod

### Scalability and Reliability

**Stateless Architecture Validation**:
- No in-memory session storage (all state in database)
- No local file storage (all files in object storage if needed)
- No pod-to-pod communication requiring specific instances
- Database connection pooling handles multiple replicas
- Validation: Scale to 3 replicas, kill random pods, verify no data loss

**Horizontal Scaling Strategy**:
- Manual scaling: `kubectl scale deployment backend --replicas=5`
- Replica count per service:
  - Backend: 2-10 replicas (handles API traffic)
  - MCP: 2-5 replicas (handles tool calls)
  - Agent: 1-3 replicas (handles AI requests)
  - Frontend: 2-5 replicas (serves UI)
- Load balancing: Kubernetes Service (round-robin by default)
- Session affinity: None required (stateless)

**Database Connection Pooling**:
- Pool size per replica: 10 connections
- Max replicas: 10 backend + 5 MCP = 15 replicas
- Total connections: 150 (well within PostgreSQL limits)
- Pool configuration: Min 2, Max 10, Idle timeout 300s
- Connection lifecycle: Acquire on request, release after response
- Validation: Scale to max replicas, verify no connection exhaustion

**Restart and Failure Recovery**:
- Pod crashes: Kubernetes automatically restarts (restart policy: Always)
- Node failures: Kubernetes reschedules pods to healthy nodes
- Database failures: Readiness probe fails, pod removed from service
- Network failures: Retry with exponential backoff (application-level)
- Validation: Chaos engineering (random pod kills, node drains)

### Integration Architecture

**Service-to-Service Communication**:

1. **Frontend → Backend API**:
   - Kubernetes Service: `backend-service.default.svc.cluster.local:8000`
   - Environment variable: `BACKEND_API_URL=http://backend-service:8000`
   - Protocol: HTTP REST
   - Load balancing: Kubernetes Service (automatic)

2. **Backend → MCP Server**:
   - Kubernetes Service: `mcp-service.default.svc.cluster.local:8001`
   - Environment variable: `MCP_SERVER_URL=http://mcp-service:8001`
   - Protocol: HTTP (MCP protocol over HTTP)
   - Load balancing: Kubernetes Service (automatic)

3. **Agent Service → MCP Server**:
   - Kubernetes Service: `mcp-service.default.svc.cluster.local:8001`
   - Environment variable: `MCP_SERVER_URL=http://mcp-service:8001`
   - Protocol: HTTP (MCP protocol over HTTP)
   - Tool execution: Agent calls MCP server, MCP server executes tools

4. **Backend → Database**:
   - External service: Neon PostgreSQL (outside Kubernetes)
   - Environment variable: `DATABASE_URL` (from Secret)
   - Protocol: PostgreSQL wire protocol
   - Connection pooling: SQLAlchemy or equivalent

5. **Agent Service → OpenAI API**:
   - External service: OpenAI API (outside Kubernetes)
   - Environment variable: `OPENAI_API_KEY` (from Secret)
   - Protocol: HTTPS REST
   - Egress: Kubernetes allows outbound HTTPS by default

**Network Policies** (optional, out of scope for initial Phase IV):
- Allow frontend → backend
- Allow backend → MCP server
- Allow agent → MCP server
- Allow all → database (external)
- Allow all → OpenAI API (external)

### Environment Configuration

**ConfigMap Strategy** (non-sensitive):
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

**Secret Strategy** (sensitive):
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

**Environment-Specific Configuration**:
- Dev: Lower resource limits, verbose logging, test database
- Staging: Production-like resources, info logging, staging database
- Prod: Full resources, error logging only, production database

**Secret Management**:
- Never commit secrets to version control
- Use `.gitignore` for secret files
- Manual secret creation: `kubectl create secret generic app-secrets --from-literal=DATABASE_URL=...`
- Alternative: External secret management (Vault, AWS Secrets Manager) - out of scope for Phase IV

---

## Architectural Decision Points

### ADR Candidates

The following decisions may warrant Architecture Decision Records (ADRs):

1. **Docker Base Image Selection**
   - Decision: `python:3.11-slim` vs `python:3.11-alpine` vs `distroless`
   - Impact: Image size, security surface, compatibility
   - Alternatives: Alpine (smaller but compatibility issues), Distroless (most secure but harder to debug)

2. **Kubernetes Service Type for Frontend**
   - Decision: LoadBalancer vs NodePort vs Ingress
   - Impact: External access pattern, cloud provider dependency
   - Alternatives: Ingress (more features but requires controller), NodePort (simpler but less flexible)

3. **Database Connection Pooling Configuration**
   - Decision: Pool size, timeout values, connection lifecycle
   - Impact: Resource usage, performance, reliability
   - Alternatives: Larger pools (more connections but higher overhead), smaller pools (fewer connections but potential bottlenecks)

**Recommendation**: Create ADRs for decisions 1 and 2 after research phase, as they have long-term architectural impact.

---

## Validation and Testing Strategy

### Deployment Validation

1. **Container Build Validation**:
   - All Dockerfiles build successfully
   - Images run locally with docker-compose
   - Services communicate correctly in local environment

2. **Kubernetes Deployment Validation**:
   - All manifests apply without errors
   - All pods reach Running state
   - All services are created and accessible

3. **Health Check Validation**:
   - Liveness probes return 200 OK
   - Readiness probes return 200 OK when ready
   - Readiness probes return 503 when not ready (simulate database failure)

4. **Scaling Validation**:
   - Scale each service to 3 replicas
   - Verify all replicas are Running
   - Verify load balancing across replicas
   - Scale back to 1 replica

5. **Restart Resilience Validation**:
   - Kill random pods during active usage
   - Verify automatic restart
   - Verify no data loss
   - Verify no user-visible errors

6. **Environment Configuration Validation**:
   - Deploy to dev namespace with dev ConfigMap/Secret
   - Deploy to staging namespace with staging ConfigMap/Secret
   - Verify each environment uses correct configuration

7. **Phase III Behavior Validation**:
   - Run all Phase III user acceptance tests
   - Verify identical behavior in Kubernetes vs Phase III
   - Verify no regressions in functionality

### Success Criteria Validation

Map to spec.md Success Criteria:
- **SC-001**: Build all Docker images, run with docker-compose, verify identical behavior
- **SC-002**: Apply manifests, verify all pods Running within 2 minutes
- **SC-003**: Scale 1→5→1, verify no errors or data loss
- **SC-004**: Random pod kills during usage, verify recovery <30s
- **SC-005**: Simulate failures, verify health checks detect within 10s
- **SC-006**: Deploy to dev/staging/prod, verify environment-specific config
- **SC-007**: Run Phase III test suite, verify 100% pass rate
- **SC-008**: Load test with 100 concurrent users, verify no degradation
- **SC-009**: Scale to 10 backend replicas, verify no connection exhaustion
- **SC-010**: Rolling update, verify zero downtime

---

## Implementation Phases

### Phase 0: Research (1-2 days)
- Research Docker best practices
- Research Kubernetes resource sizing
- Research health check patterns
- Research database connection pooling
- Document findings in research.md

### Phase 1: Design (1-2 days)
- Define Kubernetes resource specifications (data-model.md)
- Define health check API contracts (contracts/)
- Create deployment quickstart guide (quickstart.md)
- Update agent context with Phase IV technologies

### Phase 2: Task Generation (via /sp.tasks)
- Break down implementation into atomic tasks
- Organize tasks by user story (containerization, deployment, scaling, etc.)
- Define task dependencies and parallel opportunities
- Create tasks.md for implementation phase

### Phase 3: Implementation (via /sp.implement)
- Execute tasks from tasks.md
- Create Dockerfiles for all services
- Create Kubernetes manifests
- Create docker-compose for local testing
- Validate deployment and scaling

---

## Risk Analysis

### Technical Risks

1. **Stateless Architecture Violations**
   - Risk: Phase III code may have hidden stateful behavior
   - Mitigation: Thorough code review, chaos testing, multi-replica validation
   - Impact: High (violates Phase IV constitutional requirement)

2. **Database Connection Exhaustion**
   - Risk: Multiple replicas may exhaust database connections
   - Mitigation: Connection pooling, pool size tuning, monitoring
   - Impact: Medium (degrades performance, prevents scaling)

3. **Health Check False Positives**
   - Risk: Health checks may incorrectly report unhealthy state
   - Mitigation: Proper timeout configuration, dependency checking
   - Impact: Medium (causes unnecessary restarts, service disruption)

4. **Resource Limit Misconfiguration**
   - Risk: Limits too low (OOMKilled), limits too high (resource waste)
   - Mitigation: Load testing, gradual tuning, monitoring
   - Impact: Medium (affects reliability and cost)

5. **Secret Management**
   - Risk: Secrets accidentally committed to version control
   - Mitigation: .gitignore, pre-commit hooks, secret scanning
   - Impact: High (security breach)

### Operational Risks

1. **Deployment Complexity**
   - Risk: Manual deployment process is error-prone
   - Mitigation: Detailed quickstart.md, validation scripts
   - Impact: Low (Phase IV scope is manual deployment)

2. **Environment Configuration Drift**
   - Risk: Dev/staging/prod configurations diverge
   - Mitigation: Consistent ConfigMap/Secret structure, documentation
   - Impact: Medium (causes environment-specific bugs)

---

## Next Steps

1. **Complete Phase 0**: Generate research.md with Docker/Kubernetes best practices
2. **Complete Phase 1**: Generate data-model.md, contracts/, quickstart.md
3. **Run /sp.tasks**: Generate atomic implementation tasks
4. **User Approval**: Review and approve plan before proceeding to implementation
5. **Run /sp.implement**: Execute approved tasks to build Phase IV infrastructure

---

**Plan Status**: ✅ COMPLETE - Ready for research phase (Phase 0)
