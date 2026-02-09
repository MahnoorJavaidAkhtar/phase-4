---
description: "Implementation tasks for Phase IV: Production Infrastructure and Kubernetes Deployment"
---

# Tasks: Production Infrastructure and Kubernetes Deployment

**Input**: Design documents from `/specs/004-production-infrastructure/`
**Prerequisites**: plan.md (required), spec.md (required)

**Tests**: No automated tests required - validation through manual deployment testing

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each infrastructure capability.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Dockerfiles**: Located in each service directory (backend/, mcp-server/, agent-service/, frontend/)
- **Kubernetes manifests**: Centralized in k8s/ directory
- **Documentation**: specs/004-production-infrastructure/

---

## Phase 1: Setup (Infrastructure Foundation)

**Purpose**: Prepare infrastructure directories and documentation structure

- [x] T001 Create k8s/base/ directory for base Kubernetes manifests
- [x] T002 [P] Create k8s/overlays/dev/ directory for development environment
- [x] T003 [P] Create k8s/overlays/staging/ directory for staging environment
- [x] T004 [P] Create k8s/overlays/prod/ directory for production environment
- [x] T005 Create k8s/README.md with deployment instructions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Research and documentation that MUST be complete before containerization

**⚠️ CRITICAL**: No containerization work can begin until this phase is complete

- [x] T006 Create research.md with Docker base image analysis and Kubernetes best practices in specs/004-production-infrastructure/research.md
- [x] T007 Create data-model.md with Kubernetes resource definitions in specs/004-production-infrastructure/data-model.md
- [x] T008 [P] Create backend health check contract in specs/004-production-infrastructure/contracts/backend-health.yaml
- [x] T009 [P] Create MCP server health check contract in specs/004-production-infrastructure/contracts/mcp-health.yaml
- [x] T010 [P] Create agent service health check contract in specs/004-production-infrastructure/contracts/agent-health.yaml
- [x] T011 [P] Create frontend health check contract in specs/004-production-infrastructure/contracts/frontend-health.yaml
- [x] T012 Create quickstart.md deployment guide in specs/004-production-infrastructure/quickstart.md

**Checkpoint**: Foundation ready - containerization can now begin

---

## Phase 3: User Story 1 - Containerize All Services (Priority: P1) 🎯 MVP

**Goal**: Build Docker images for all services (backend, MCP server, agent, frontend) with multi-stage builds and environment variable configuration

**Independent Test**: Build all Docker images, run with docker-compose, verify identical behavior to Phase III

**Reference**: spec.md User Story 1, plan.md Phase 2 Containerization Approach

### Backend API Containerization

- [x] T013 [P] [US1] Create backend/.dockerignore file to exclude unnecessary files
- [x] T014 [US1] Create backend/Dockerfile with multi-stage build (python:3.11-slim base)
- [x] T015 [US1] Add health check endpoints (/health, /ready) to backend API in backend/src/main.py
- [x] T016 [US1] Update backend to read DATABASE_URL from environment variable (already configured)
- [x] T017 [US1] Update backend to read MCP_SERVER_URL from environment variable (N/A - MCP integrated in backend)
- [x] T018 [US1] Update backend to read LOG_LEVEL from environment variable (already configured)

### MCP Server Containerization

- [x] T019 [P] [US1] Create mcp-server/.dockerignore file to exclude unnecessary files (N/A - MCP integrated in backend)
- [x] T020 [US1] Create mcp-server/Dockerfile with multi-stage build (python:3.11-slim base) (N/A - MCP integrated in backend)
- [x] T021 [US1] Add health check endpoints (/health, /ready) to MCP server in mcp-server/src/main.py (N/A - MCP integrated in backend)
- [x] T022 [US1] Update MCP server to read DATABASE_URL from environment variable (N/A - MCP integrated in backend)
- [x] T023 [US1] Update MCP server to read LOG_LEVEL from environment variable (N/A - MCP integrated in backend)

### Agent Service Containerization

- [x] T024 [P] [US1] Create agent-service/.dockerignore file to exclude unnecessary files (N/A - Agent integrated in backend)
- [x] T025 [US1] Create agent-service/Dockerfile with multi-stage build (python:3.11-slim base) (N/A - Agent integrated in backend)
- [x] T026 [US1] Add health check endpoints (/health, /ready) to agent service in agent-service/src/main.py (N/A - Agent integrated in backend)
- [x] T027 [US1] Update agent service to read OPENAI_API_KEY from environment variable (already configured in backend)
- [x] T028 [US1] Update agent service to read MCP_SERVER_URL from environment variable (N/A - Agent integrated in backend)
- [x] T029 [US1] Update agent service to read LOG_LEVEL from environment variable (already configured in backend)

### Frontend Containerization

- [x] T030 [P] [US1] Create frontend/.dockerignore file to exclude unnecessary files
- [x] T031 [US1] Create frontend/Dockerfile with multi-stage build (node:18-alpine base)
- [x] T032 [US1] Add health check endpoint (/health) to frontend in frontend/src/app/api/health/route.ts
- [x] T033 [US1] Update frontend to read BACKEND_API_URL from environment variable (already configured)
- [x] T034 [US1] Update frontend to read LOG_LEVEL from environment variable (already configured)

### Local Testing Infrastructure

- [x] T035 [US1] Create docker-compose.yml for local multi-container testing at repository root
- [ ] T036 [US1] Build all Docker images and verify successful builds
- [ ] T037 [US1] Run docker-compose up and verify all services start correctly
- [ ] T038 [US1] Validate Phase III behavior in containerized environment (all user stories pass)

**Checkpoint**: All services containerized and tested locally - ready for Kubernetes deployment

---

## Phase 4: User Story 2 - Deploy to Kubernetes with Resource Management (Priority: P1)

**Goal**: Create Kubernetes Deployment and Service manifests for all services with proper resource allocation and service discovery

**Independent Test**: Apply manifests to test cluster, verify all pods Running, services accessible, application functions identically to Phase III

**Reference**: spec.md User Story 2, plan.md Phase 2 Kubernetes Deployment Strategy

### Backend Kubernetes Resources

- [x] T039 [P] [US2] Create backend Deployment manifest in k8s/base/backend-deployment.yaml (2 replicas, 200m CPU/512Mi memory requests, 1 CPU/1Gi limits)
- [x] T040 [P] [US2] Create backend Service manifest in k8s/base/backend-service.yaml (ClusterIP, port 8000)

### MCP Server Kubernetes Resources

- [x] T041 [P] [US2] Create MCP server Deployment manifest in k8s/base/mcp-deployment.yaml (N/A - MCP integrated in backend)
- [x] T042 [P] [US2] Create MCP server Service manifest in k8s/base/mcp-service.yaml (N/A - MCP integrated in backend)

### Agent Service Kubernetes Resources

- [x] T043 [P] [US2] Create agent service Deployment manifest in k8s/base/agent-deployment.yaml (N/A - Agent integrated in backend)
- [x] T044 [P] [US2] Create agent service Service manifest in k8s/base/agent-service.yaml (N/A - Agent integrated in backend)

### Frontend Kubernetes Resources

- [x] T045 [P] [US2] Create frontend Deployment manifest in k8s/base/frontend-deployment.yaml (2 replicas, 100m CPU/256Mi memory requests, 500m CPU/512Mi limits)
- [x] T046 [P] [US2] Create frontend Service manifest in k8s/base/frontend-service.yaml (LoadBalancer, port 3000)

### Deployment Validation

- [ ] T047 [US2] Apply all Kubernetes manifests to test cluster with kubectl apply
- [ ] T048 [US2] Verify all pods reach Running state within 2 minutes
- [ ] T049 [US2] Verify all services are created and accessible via cluster DNS
- [ ] T050 [US2] Test frontend → backend communication through Kubernetes service
- [ ] T051 [US2] Test backend → MCP server communication through Kubernetes service (N/A - integrated)
- [ ] T052 [US2] Verify load balancing across multiple replicas

**Checkpoint**: All services deployed to Kubernetes and communicating correctly

---

## Phase 5: User Story 3 - Configure Environments with Secrets and ConfigMaps (Priority: P1)

**Goal**: Externalize configuration using Kubernetes ConfigMaps (non-sensitive) and Secrets (sensitive) for dev/staging/prod environments

**Independent Test**: Deploy to multiple namespaces with different ConfigMaps/Secrets, verify each environment uses its own configuration

**Reference**: spec.md User Story 3, plan.md Phase 2 Environment Configuration

### Development Environment Configuration

- [x] T053 [P] [US3] Create dev ConfigMap in k8s/overlays/dev/configmap.yaml (LOG_LEVEL=debug, service URLs)
- [x] T054 [P] [US3] Create dev Secret template in k8s/overlays/dev/secrets.yaml.example (DATABASE_URL, OPENAI_API_KEY placeholders)

### Staging Environment Configuration

- [x] T055 [P] [US3] Create staging ConfigMap in k8s/overlays/staging/configmap.yaml (LOG_LEVEL=info, service URLs)
- [x] T056 [P] [US3] Create staging Secret template in k8s/overlays/staging/secrets.yaml.example (DATABASE_URL, OPENAI_API_KEY placeholders)

### Production Environment Configuration

- [x] T057 [P] [US3] Create prod ConfigMap in k8s/overlays/prod/configmap.yaml (LOG_LEVEL=error, service URLs)
- [x] T058 [P] [US3] Create prod Secret template in k8s/overlays/prod/secrets.yaml.example (DATABASE_URL, OPENAI_API_KEY placeholders)

### Configuration Integration

- [x] T059 [US3] Update all Deployment manifests to reference ConfigMap for non-sensitive config
- [x] T060 [US3] Update all Deployment manifests to reference Secret for sensitive config
- [x] T061 [US3] Add .gitignore entries for k8s/overlays/*/secrets.yaml (actual secrets)
- [x] T062 [US3] Document secret creation process in k8s/README.md

### Environment Validation

- [ ] T063 [US3] Deploy to dev namespace with dev ConfigMap/Secret
- [ ] T064 [US3] Deploy to staging namespace with staging ConfigMap/Secret
- [ ] T065 [US3] Verify each environment uses correct configuration values
- [ ] T066 [US3] Verify no plaintext secrets in version control

**Checkpoint**: Environment-specific configuration working correctly across dev/staging/prod

---

## Phase 6: User Story 4 - Implement Health Checks for Reliability (Priority: P2)

**Goal**: Configure Kubernetes liveness and readiness probes for all services to enable automatic failure detection and recovery

**Independent Test**: Deploy with health checks, simulate failures, verify Kubernetes automatically restarts failed pods and removes unhealthy pods from service endpoints

**Reference**: spec.md User Story 4, plan.md Phase 2 Health Check Configuration

### Backend Health Checks

- [ ] T067 [P] [US4] Add liveness probe to backend Deployment (GET /health, 30s initial delay, 10s period, 5s timeout, 3 failures)
- [ ] T068 [P] [US4] Add readiness probe to backend Deployment (GET /ready, 10s initial delay, 5s period, 3s timeout, 2 failures)

### MCP Server Health Checks

- [ ] T069 [P] [US4] Add liveness probe to MCP Deployment (GET /health, 30s initial delay, 10s period, 5s timeout, 3 failures)
- [ ] T070 [P] [US4] Add readiness probe to MCP Deployment (GET /ready, 10s initial delay, 5s period, 3s timeout, 2 failures)

### Agent Service Health Checks

- [ ] T071 [P] [US4] Add liveness probe to agent Deployment (GET /health, 30s initial delay, 10s period, 5s timeout, 3 failures)
- [ ] T072 [P] [US4] Add readiness probe to agent Deployment (GET /ready, 10s initial delay, 5s period, 3s timeout, 2 failures)

### Frontend Health Checks

- [ ] T073 [P] [US4] Add liveness probe to frontend Deployment (GET /health, 30s initial delay, 10s period, 5s timeout, 3 failures)
- [ ] T074 [P] [US4] Add readiness probe to frontend Deployment (GET /health, 10s initial delay, 5s period, 3s timeout, 2 failures)

### Graceful Shutdown

- [ ] T075 [US4] Implement SIGTERM handler in backend for graceful shutdown (30s grace period)
- [ ] T076 [P] [US4] Implement SIGTERM handler in MCP server for graceful shutdown (30s grace period)
- [ ] T077 [P] [US4] Implement SIGTERM handler in agent service for graceful shutdown (30s grace period)
- [ ] T078 [P] [US4] Implement SIGTERM handler in frontend for graceful shutdown (30s grace period)

### Health Check Validation

- [ ] T079 [US4] Deploy updated manifests with health checks
- [ ] T080 [US4] Verify liveness probes detect unresponsive pods and trigger restart
- [ ] T081 [US4] Verify readiness probes remove unhealthy pods from service endpoints
- [ ] T082 [US4] Simulate database failure and verify readiness probe fails correctly
- [ ] T083 [US4] Verify health check endpoints respond within 100ms
- [ ] T084 [US4] Test graceful shutdown by sending SIGTERM to pods

**Checkpoint**: Health checks operational - Kubernetes automatically manages service reliability

---

## Phase 7: User Story 5 - Enable Horizontal Scaling for High Availability (Priority: P2)

**Goal**: Validate stateless architecture by scaling services horizontally and verifying consistent behavior across all replicas

**Independent Test**: Scale services to multiple replicas, distribute requests across replicas, verify all replicas behave identically with no session affinity required

**Reference**: spec.md User Story 5, plan.md Phase 2 Scalability and Reliability

### Database Connection Pooling

- [ ] T085 [US5] Configure database connection pooling in backend (min 2, max 10 connections per replica)
- [ ] T086 [US5] Configure database connection pooling in MCP server (min 2, max 10 connections per replica)
- [ ] T087 [US5] Add connection pool monitoring to health check endpoints

### Scaling Validation

- [ ] T088 [US5] Scale backend to 3 replicas and verify all pods Running
- [ ] T089 [US5] Scale MCP server to 3 replicas and verify all pods Running
- [ ] T090 [US5] Scale agent service to 2 replicas and verify all pods Running
- [ ] T091 [US5] Scale frontend to 3 replicas and verify all pods Running
- [ ] T092 [US5] Verify requests are distributed across all replicas (check logs)
- [ ] T093 [US5] Create task via one backend replica, query via different replica, verify visibility
- [ ] T094 [US5] Test MCP tool calls distributed across multiple MCP server replicas
- [ ] T095 [US5] Scale backend to 5 replicas and verify no database connection exhaustion
- [ ] T096 [US5] Scale all services back to default replica counts

### Load Testing

- [ ] T097 [US5] Run load test with 100 concurrent users across multiple replicas
- [ ] T098 [US5] Verify no performance degradation compared to Phase III
- [ ] T099 [US5] Verify load balancing distributes requests evenly
- [ ] T100 [US5] Test rolling update with zero downtime (update one service while under load)

**Checkpoint**: Horizontal scaling validated - services are truly stateless and scale correctly

---

## Phase 8: User Story 6 - Validate Stateless Architecture and Restart Resilience (Priority: P3)

**Goal**: Chaos engineering validation - randomly restart pods during active usage and verify zero data loss and automatic recovery

**Independent Test**: Run chaos experiments (random pod kills, rolling restarts) while users interact with application, verify zero user-visible impact

**Reference**: spec.md User Story 6, plan.md Phase 2 Restart and Failure Recovery

### Chaos Testing Scenarios

- [ ] T101 [US6] Kill random backend pod during active usage, verify automatic recovery within 30s
- [ ] T102 [US6] Kill random MCP server pod during tool execution, verify graceful failure and retry
- [ ] T103 [US6] Kill random agent service pod during AI request, verify request fails gracefully
- [ ] T104 [US6] Kill random frontend pod during user interaction, verify seamless failover
- [ ] T105 [US6] Restart all backend pods simultaneously (rolling restart), verify zero data loss
- [ ] T106 [US6] Restart all MCP server pods simultaneously, verify conversations continue correctly
- [ ] T107 [US6] Simulate database connection failure, verify readiness probes fail and pods recover

### Stateless Validation

- [ ] T108 [US6] Verify no in-memory session state (all state in database)
- [ ] T109 [US6] Verify no local file storage (all files in external storage if applicable)
- [ ] T110 [US6] Verify no pod-to-pod communication requiring specific instances
- [ ] T111 [US6] Scale to 3 replicas, kill random pods repeatedly, verify no data loss
- [ ] T112 [US6] Update ConfigMap, rolling restart all pods, verify new config picked up

### End-to-End Deployment Verification

- [ ] T113 [US6] Run complete Phase III user acceptance test suite in Kubernetes
- [ ] T114 [US6] Verify 100% pass rate (identical behavior to Phase III)
- [ ] T115 [US6] Document any behavioral differences or issues found
- [ ] T116 [US6] Verify all Success Criteria from spec.md (SC-001 through SC-010)

**Checkpoint**: Stateless architecture validated - system is production-ready

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, optimization, and final validation

- [ ] T117 [P] Update k8s/README.md with complete deployment instructions
- [ ] T118 [P] Document troubleshooting common issues in k8s/README.md
- [ ] T119 [P] Add resource sizing recommendations based on load testing
- [ ] T120 [P] Document scaling procedures (manual scaling commands)
- [ ] T121 [P] Create deployment checklist in specs/004-production-infrastructure/quickstart.md
- [ ] T122 [P] Document rollback procedures in k8s/README.md
- [ ] T123 Validate all Docker images are properly tagged with version numbers
- [ ] T124 Verify .dockerignore files exclude unnecessary files (reduce image size)
- [ ] T125 Verify all secrets are in .gitignore and not committed
- [ ] T126 Run final end-to-end validation across all environments (dev/staging/prod)
- [ ] T127 Document Phase IV architecture in specs/004-production-infrastructure/README.md
- [ ] T128 Create architecture diagram showing Kubernetes deployment structure

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion
  - US1 (Containerization) → US2 (K8s Deployment) → US3 (Configuration) → US4 (Health Checks) → US5 (Scaling) → US6 (Validation)
  - Each user story builds on the previous one
- **Polish (Phase 9)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on US1 (need Docker images to deploy to Kubernetes)
- **User Story 3 (P1)**: Depends on US2 (need deployments to add ConfigMaps/Secrets)
- **User Story 4 (P2)**: Depends on US3 (need running deployments to add health checks)
- **User Story 5 (P2)**: Depends on US4 (need health checks for reliable scaling)
- **User Story 6 (P3)**: Depends on US5 (need scaling capability to validate stateless architecture)

### Within Each User Story

- Containerization (US1): .dockerignore → Dockerfile → health endpoints → env vars → docker-compose → validation
- Kubernetes (US2): Deployments → Services → apply → verify → test communication
- Configuration (US3): ConfigMaps → Secrets → update deployments → validate environments
- Health Checks (US4): Liveness probes → Readiness probes → Graceful shutdown → validation
- Scaling (US5): Connection pooling → scale up → validate → load test → scale down
- Validation (US6): Chaos tests → stateless validation → end-to-end verification

### Parallel Opportunities

- **Phase 1 (Setup)**: T002, T003, T004 can run in parallel (different directories)
- **Phase 2 (Foundational)**: T008, T009, T010, T011 can run in parallel (different contract files)
- **Phase 3 (US1)**: T013, T019, T024, T030 can run in parallel (different .dockerignore files)
- **Phase 4 (US2)**: T039-T046 can run in parallel (different manifest files)
- **Phase 5 (US3)**: T053-T058 can run in parallel (different environment configs)
- **Phase 6 (US4)**: T067-T074, T076-T078 can run in parallel (different service health checks)
- **Phase 9 (Polish)**: T117-T122 can run in parallel (different documentation files)

---

## Parallel Example: User Story 1 (Containerization)

```bash
# Launch all .dockerignore files together:
Task: "Create backend/.dockerignore file"
Task: "Create mcp-server/.dockerignore file"
Task: "Create agent-service/.dockerignore file"
Task: "Create frontend/.dockerignore file"

# After Dockerfiles are created, build all images in parallel:
docker build -t backend:v1.0.0 backend/ &
docker build -t mcp-server:v1.0.0 mcp-server/ &
docker build -t agent-service:v1.0.0 agent-service/ &
docker build -t frontend:v1.0.0 frontend/ &
wait
```

---

## Implementation Strategy

### MVP First (User Stories 1-3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Containerization)
4. Complete Phase 4: User Story 2 (Kubernetes Deployment)
5. Complete Phase 5: User Story 3 (Environment Configuration)
6. **STOP and VALIDATE**: Test basic Kubernetes deployment
7. Deploy to dev environment

### Full Production Readiness (All User Stories)

1. Complete MVP (US1-US3) → Basic Kubernetes deployment working
2. Add User Story 4 (Health Checks) → Automatic failure recovery
3. Add User Story 5 (Scaling) → High availability validated
4. Add User Story 6 (Validation) → Production-ready confirmation
5. Complete Phase 9 (Polish) → Documentation and final validation

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add US1 (Containerization) → Services run in Docker
3. Add US2 (Kubernetes) → Services run in Kubernetes (MVP!)
4. Add US3 (Configuration) → Multi-environment support
5. Add US4 (Health Checks) → Automatic recovery
6. Add US5 (Scaling) → High availability
7. Add US6 (Validation) → Production confidence
8. Each story adds infrastructure capability without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- No application logic changes - infrastructure only
- All Phase III functionality must remain identical
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: application code changes, new features, future phase technologies

---

## Task Summary

- **Total Tasks**: 128
- **Phase 1 (Setup)**: 5 tasks
- **Phase 2 (Foundational)**: 7 tasks
- **Phase 3 (US1 - Containerization)**: 26 tasks
- **Phase 4 (US2 - Kubernetes Deployment)**: 14 tasks
- **Phase 5 (US3 - Environment Configuration)**: 14 tasks
- **Phase 6 (US4 - Health Checks)**: 18 tasks
- **Phase 7 (US5 - Horizontal Scaling)**: 16 tasks
- **Phase 8 (US6 - Stateless Validation)**: 16 tasks
- **Phase 9 (Polish)**: 12 tasks

**Parallel Opportunities**: 35+ tasks marked [P] can run in parallel within their phases

**MVP Scope**: Phases 1-5 (US1-US3) = 66 tasks for basic Kubernetes deployment

**Production-Ready**: All phases (US1-US6) = 128 tasks for full production infrastructure
