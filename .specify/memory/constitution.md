<!--
Sync Impact Report:
- Version: 1.1.0 → 1.2.0 (Phase IV production infrastructure amendment)
- Modified Principles:
  - Section III (Phase Governance): Split Phase III into Phase III (AI/Agents) and Phase IV (Production Infrastructure)
  - Section IV (Technology Stack Constraints): Added Phase IV Technology Matrix for production deployment
- Added Sections:
  - Phase IV boundaries and scope (containerization, orchestration, cloud-native)
  - Phase IV Technology Matrix (Docker, Kubernetes, cloud platforms, observability)
  - Phase IV enforcement rules (stateless services, no feature changes)
- Removed Sections: None
- Templates Status:
  ✅ spec-template.md - No changes required (technology-agnostic)
  ✅ plan-template.md - No changes required (references constitution check)
  ✅ tasks-template.md - No changes required (phase-agnostic structure)
- Follow-up TODOs: None
- Rationale: Phase IV enables production-ready deployment infrastructure without altering application behavior or introducing new features. Separates AI/agent capabilities (Phase III) from infrastructure concerns (Phase IV).
-->

# Evolution of Todo Project Constitution

## Core Principles

### I. Spec-Driven Development (MANDATORY)

**No agent may write code without approved specifications and tasks.**

All development work MUST follow this strict sequence:
1. **Constitution** → Defines project-wide principles and constraints
2. **Specification** → Captures user requirements and acceptance criteria
3. **Plan** → Defines technical approach and architecture decisions
4. **Tasks** → Breaks down implementation into testable units
5. **Implementation** → Agents execute approved tasks only

**Rationale**: Spec-Driven Development ensures all work is traceable, intentional, and aligned with user requirements. It prevents scope creep, feature invention, and architectural drift.

**Non-Negotiable Rules**:
- Agents MUST NOT write production code without an approved spec.md and tasks.md
- Agents MUST NOT invent features or requirements not explicitly specified
- All refinements MUST occur at the specification level, not during implementation
- Any deviation from approved specifications requires explicit user approval and spec update

### II. Agent Autonomy & Human Oversight

**Agents execute; humans decide.**

Agents are autonomous executors of approved specifications. Humans provide requirements, approve plans, and make architectural decisions.

**Agent Responsibilities**:
- Execute tasks from approved tasks.md files
- Report blockers and ambiguities immediately
- Suggest architectural decisions but never implement without approval
- Create Prompt History Records (PHRs) for all interactions
- Propose Architecture Decision Records (ADRs) for significant decisions

**Human Responsibilities**:
- Define requirements and acceptance criteria
- Approve specifications, plans, and tasks before implementation
- Make architectural decisions when multiple valid approaches exist
- Resolve ambiguities and provide clarifications
- Review and approve ADRs

**Prohibited Agent Behaviors**:
- Manual coding by humans (agents execute all implementation)
- Feature invention or scope expansion beyond specifications
- Architectural decisions without human approval
- Implementation before spec/plan/tasks approval
- Deviation from approved specifications without explicit consent

**Rationale**: Clear separation of concerns ensures agents work efficiently within defined boundaries while humans maintain strategic control.

### III. Phase Governance

**Each phase is strictly scoped by its specification. Future-phase features MUST NOT leak into earlier phases.**

The Evolution of Todo project spans multiple phases, each with distinct architectural characteristics and technology allowances. Each phase:
- Has its own specification defining scope and deliverables
- Builds incrementally on previous phases
- MUST NOT include features designated for future phases
- May only evolve architecture through updated specs and plans

**Phase Boundaries**:
- **Phase I**: In-memory console application only
  - Core todo functionality (CLI-based)
  - Local in-memory storage (no persistence)
  - No web interface, no authentication, no database

- **Phase II**: Full-stack web application
  - Backend REST API
  - Database persistence (Neon PostgreSQL)
  - Web frontend (Next.js)
  - User authentication (Better Auth)
  - Multi-user support

- **Phase III**: AI and agent capabilities
  - AI-powered features (OpenAI SDK, LangChain)
  - Agent frameworks and orchestration
  - MCP (Model Context Protocol) integration
  - Intelligent task management and automation
  - Natural language processing
  - **CONSTRAINT**: Phase III focuses on AI/agent FEATURES only, not production infrastructure

- **Phase IV**: Production infrastructure and deployment
  - Containerization (Docker)
  - Service orchestration (Kubernetes)
  - Cloud-native deployment practices
  - Environment-based configuration
  - Horizontal scalability and stateless services
  - Externalized state via database and services
  - Observability and monitoring
  - **CONSTRAINT**: Phase IV focuses on deployment, scalability, and reliability ONLY
  - **NO NEW FEATURES**: AI logic, agents, and MCP behavior remain unchanged from Phase III
  - **STATELESS MANDATE**: All services MUST be stateless; persistence MUST remain external

**Technology Allowances by Phase**:
- **Phase I**: Python console application only
- **Phase II**: Web frontend, REST API, PostgreSQL database, authentication allowed
- **Phase III**: AI frameworks, agent frameworks, MCP integration allowed (application features)
- **Phase IV**: Docker, Kubernetes, cloud platforms, observability tools allowed (infrastructure only)

**Enforcement Rules**:
- Agents MUST verify current phase before implementing any feature
- Any feature request MUST be validated against current phase scope
- Technology choices MUST comply with phase-specific allowances (see Section IV)
- Cross-phase dependencies MUST be explicitly documented in specifications
- Architecture evolution MUST be documented via ADRs and reflected in updated specs
- **Phase IV Specific**: No application behavior changes; infrastructure evolution only

**Rationale**: Strict phase governance prevents premature optimization, maintains focus on current deliverables, ensures each phase delivers a complete testable increment, and enforces technology discipline to avoid scope creep. Separating AI capabilities (Phase III) from infrastructure concerns (Phase IV) allows independent evolution of features and deployment architecture.

### IV. Technology Stack Constraints

**Technology choices are phase-specific and fixed to ensure consistency, maintainability, and phase isolation.**

This section serves as the **authoritative technology policy** for the Evolution of Todo project. All technology decisions MUST comply with the phase-specific matrices below.

#### Phase I Technology Matrix

**Architecture**: In-memory console application only

**Allowed Technologies**:
- **Language**: Python 3.11+
- **Storage**: In-memory data structures only (lists, dictionaries)
- **Interface**: Command-line interface (CLI) only
- **Testing**: pytest (optional, if tests requested)

**Prohibited in Phase I**:
- ❌ Web frameworks (FastAPI, Flask, Django, etc.)
- ❌ Databases (PostgreSQL, SQLite, MongoDB, etc.)
- ❌ ORMs (SQLModel, SQLAlchemy, etc.)
- ❌ Authentication libraries
- ❌ Frontend frameworks
- ❌ HTTP clients/servers
- ❌ File persistence (JSON, CSV, pickle, etc.)
- ❌ AI or agent frameworks

**Rationale**: Phase I focuses on core business logic without infrastructure complexity. In-memory storage ensures simplicity and rapid iteration.

#### Phase II Technology Matrix

**Architecture**: Full-stack web application with REST API and database persistence

**Backend Stack**:
- **Language**: Python 3.11+
- **API Framework**: FastAPI (or Python REST framework)
- **Database**: Neon Serverless PostgreSQL
- **ORM/Data Layer**: SQLModel or equivalent Python ORM
- **Authentication**: Better Auth (or equivalent Python auth library)
- **Testing**: pytest (optional, if tests requested)

**Frontend Stack**:
- **Framework**: Next.js (React)
- **Language**: TypeScript
- **Styling**: TailwindCSS or as specified in phase specs
- **Authentication Client**: Better Auth client integration
- **Testing**: Jest, React Testing Library (optional, if tests requested)

**Allowed in Phase II**:
- ✅ REST API endpoints
- ✅ Database persistence (Neon PostgreSQL)
- ✅ User authentication and authorization
- ✅ Web frontend (Next.js/React)
- ✅ HTTP clients and servers
- ✅ Session management
- ✅ Multi-user support

**Prohibited in Phase II**:
- ❌ AI frameworks (OpenAI SDK, LangChain, etc.)
- ❌ Agent frameworks (OpenAI Agents SDK, AutoGPT, etc.)
- ❌ Container orchestration (Kubernetes, Docker Swarm)
- ❌ Message queues (Kafka, RabbitMQ)
- ❌ Service mesh (Dapr, Istio)
- ❌ Advanced cloud infrastructure

**Rationale**: Phase II introduces web capabilities and persistence while maintaining architectural simplicity. Better Auth provides modern authentication without complexity. Neon PostgreSQL offers serverless database without infrastructure overhead.

#### Phase III Technology Matrix

**Architecture**: AI-powered application with agent capabilities

**Additional Allowed Technologies** (beyond Phase II):
- **AI/ML Frameworks**: OpenAI SDK, LangChain, custom ML models
- **Agent Frameworks**: OpenAI Agents SDK, custom agent implementations
- **MCP Integration**: Model Context Protocol servers and clients
- **Natural Language Processing**: NLP libraries and tools
- **AI Orchestration**: Agent workflow and coordination tools

**Allowed in Phase III**:
- ✅ AI-powered features and intelligent automation
- ✅ Agent-based task execution
- ✅ MCP server and client implementations
- ✅ Natural language interfaces
- ✅ Machine learning model integration
- ✅ Intelligent task recommendations

**Prohibited in Phase III**:
- ❌ Production containerization (Docker for deployment)
- ❌ Container orchestration (Kubernetes)
- ❌ Cloud-native deployment infrastructure
- ❌ Horizontal scaling infrastructure
- ❌ Production observability platforms

**Rationale**: Phase III enables AI and agent capabilities as application features. Infrastructure concerns are deferred to Phase IV to maintain separation of concerns between feature development and deployment architecture.

#### Phase IV Technology Matrix

**Architecture**: Cloud-native, production-ready infrastructure with horizontal scalability

**Additional Allowed Technologies** (beyond Phase III):
- **Containerization**: Docker, container registries
- **Orchestration**: Kubernetes, Helm charts, kubectl
- **Cloud Platforms**: AWS (ECS, EKS, Lambda), Azure (AKS, Container Apps), GCP (GKE, Cloud Run)
- **Configuration Management**: Environment variables, ConfigMaps, Secrets, external config services
- **Observability**: Prometheus, Grafana, OpenTelemetry, ELK stack, cloud-native monitoring
- **Service Mesh**: Istio, Linkerd, Dapr (optional)
- **Load Balancing**: Nginx, HAProxy, cloud load balancers
- **CI/CD**: GitHub Actions, GitLab CI, Jenkins, ArgoCD
- **Infrastructure as Code**: Terraform, Pulumi, CloudFormation

**Allowed in Phase IV**:
- ✅ Docker containerization of all services
- ✅ Kubernetes deployment manifests and orchestration
- ✅ Horizontal pod autoscaling
- ✅ Environment-based configuration (dev, staging, prod)
- ✅ Stateless service architecture
- ✅ External state management (database, cache, object storage)
- ✅ Production monitoring and alerting
- ✅ Distributed tracing and logging
- ✅ Cloud-native deployment patterns
- ✅ Infrastructure automation and IaC

**Prohibited in Phase IV**:
- ❌ New product features or user-facing functionality
- ❌ Changes to AI logic, agent behavior, or MCP integration
- ❌ Modifications to application business logic
- ❌ New API endpoints (unless purely for health/metrics)
- ❌ Database schema changes (unless for performance/scaling)
- ❌ Stateful services (all services MUST be stateless)

**Phase IV Enforcement Rules**:
- **Stateless Mandate**: All services MUST be stateless; no in-memory session state
- **External Persistence**: All state MUST be externalized (database, cache, object storage)
- **No Feature Changes**: Application behavior MUST remain identical to Phase III
- **Infrastructure Only**: Changes limited to deployment, scaling, monitoring, and reliability
- **Backward Compatibility**: Phase IV deployments MUST be compatible with Phase III code

**Rationale**: Phase IV transforms the application into a production-ready, cloud-native system with horizontal scalability and operational excellence. By prohibiting feature changes, Phase IV maintains strict separation between application development (Phases I-III) and infrastructure evolution. Stateless services enable horizontal scaling and cloud-native deployment patterns.

#### Technology Exception Process

**Technology substitutions or additions require**:
1. Documented justification in an ADR (Architecture Decision Record)
2. Explicit user approval
3. Updated constitution with version bump
4. Updated phase specifications
5. Migration plan for existing code (if applicable)

**Exception Examples**:
- Substituting SQLAlchemy for SQLModel → Requires ADR + approval
- Adding Redis for caching in Phase II → Requires ADR + approval + constitution amendment
- Using Django instead of FastAPI → Requires ADR + approval + constitution amendment
- Adding Istio service mesh in Phase IV → Requires ADR + approval (within Phase IV scope)

**Rationale**: Fixed technology choices reduce decision fatigue, ensure team expertise alignment, maintain architectural consistency, and enforce phase discipline. Exceptions are allowed but must be deliberate and documented.

### V. Quality & Architecture Standards

**Clean architecture and stateless services are mandatory where applicable.**

**Architecture Principles**:
- **Clean Architecture**: Separate concerns (domain, application, infrastructure layers)
- **Stateless Services**: Services MUST NOT maintain session state (use external state stores)
- **API-First Design**: All functionality exposed via well-defined APIs
- **Idempotency**: Write operations MUST be idempotent where possible
- **Error Handling**: Explicit error types, structured error responses
- **Observability**: Structured logging, metrics, and tracing required

**Code Quality Standards**:
- **Type Safety**: Full type annotations (Python type hints, TypeScript strict mode)
- **Linting**: Code MUST pass configured linters (ruff, eslint)
- **Formatting**: Consistent formatting (black, prettier)
- **Documentation**: Public APIs MUST have docstrings/JSDoc
- **Complexity**: Cyclomatic complexity <10 per function (justify exceptions in ADRs)

**Rationale**: Quality standards ensure maintainability, scalability, and team velocity over the project lifecycle.

### VI. Testing & Validation Requirements

**Tests are optional but when included MUST follow Test-Driven Development (TDD).**

**Testing Policy**:
- Tests are OPTIONAL unless explicitly requested in feature specifications
- When tests ARE requested, TDD is MANDATORY:
  1. Write tests FIRST
  2. Ensure tests FAIL (Red)
  3. Implement feature (Green)
  4. Refactor (Refactor)

**Test Categories** (when applicable):
- **Contract Tests**: Verify API contracts and interfaces
- **Integration Tests**: Verify component interactions
- **Unit Tests**: Verify individual function behavior
- **End-to-End Tests**: Verify complete user journeys

**Test Requirements** (when tests are included):
- Tests MUST be written before implementation
- Tests MUST fail before implementation begins
- All tests MUST pass before task completion
- Test coverage targets defined per-phase in specifications

**Rationale**: Optional testing with mandatory TDD when tests are requested balances velocity with quality, allowing rapid prototyping while ensuring rigor when needed.

## Development Workflow

### Specification Workflow

1. **User Input**: User provides feature description or requirement
2. **Specification Creation** (`/sp.specify`): Agent creates spec.md with user stories and acceptance criteria
3. **Clarification** (`/sp.clarify`): Agent identifies ambiguities and asks targeted questions
4. **User Approval**: User reviews and approves specification
5. **Planning** (`/sp.plan`): Agent creates implementation plan with architecture decisions
6. **Task Generation** (`/sp.tasks`): Agent breaks down plan into executable tasks
7. **Implementation** (`/sp.implement`): Agent executes approved tasks
8. **Commit & PR** (`/sp.git.commit_pr`): Agent commits changes and creates pull request

### Prompt History Records (PHRs)

**Every user interaction MUST be recorded in a PHR.**

**PHR Creation Rules**:
- Create PHR after completing any user request
- Route PHRs to appropriate subdirectory:
  - `history/prompts/constitution/` for constitution-related work
  - `history/prompts/<feature-name>/` for feature-specific work
  - `history/prompts/general/` for general queries
- Capture full user input (verbatim, not truncated)
- Include representative agent response
- Fill all metadata fields (stage, date, model, files, tests)

**PHR Stages**:
- `constitution`: Constitution creation/updates
- `spec`: Specification work
- `plan`: Planning and architecture
- `tasks`: Task breakdown
- `red`: Writing failing tests
- `green`: Implementing features
- `refactor`: Code refactoring
- `explainer`: Documentation and explanations
- `misc`: Other feature-related work
- `general`: Non-feature work

### Architecture Decision Records (ADRs)

**Significant architectural decisions MUST be documented in ADRs.**

**ADR Trigger Test** (all three must be true):
1. **Impact**: Does this decision have long-term consequences? (e.g., framework choice, data model, API design, security approach, platform selection)
2. **Alternatives**: Were multiple viable options considered?
3. **Scope**: Is this decision cross-cutting and influential to system design?

**ADR Suggestion Process**:
- Agent detects significant decision during planning or implementation
- Agent suggests: "📋 Architectural decision detected: [brief description]. Document reasoning and tradeoffs? Run `/sp.adr [decision-title]`"
- Wait for user consent
- Never auto-create ADRs

**ADR Storage**: `history/adr/`

## Compliance & Enforcement

### Constitution Supremacy

This constitution supersedes all other practices, guidelines, and conventions. In case of conflict:
1. Constitution principles take precedence
2. Phase specifications must align with constitution
3. Implementation plans must comply with constitution
4. Tasks must enforce constitutional requirements

### Validation Gates

**Pre-Implementation Gates**:
- [ ] Specification approved by user
- [ ] Plan includes Constitution Check section
- [ ] All technology choices comply with Section IV
- [ ] Phase scope verified against Section III
- [ ] Tasks reference approved spec and plan

**Post-Implementation Gates**:
- [ ] All tasks completed as specified
- [ ] Tests pass (if tests were requested)
- [ ] Code quality standards met (Section V)
- [ ] PHR created for the work session
- [ ] ADRs created for significant decisions (if applicable)

### Amendment Process

**Constitution amendments require**:
1. Documented justification (why amendment needed)
2. Impact analysis (what changes across specs/plans/tasks)
3. User approval
4. Version bump following semantic versioning:
   - **MAJOR**: Backward-incompatible changes (principle removal/redefinition)
   - **MINOR**: New principles or materially expanded guidance
   - **PATCH**: Clarifications, wording fixes, non-semantic refinements
5. Migration plan for existing specifications and code
6. Update to all dependent templates and documentation

### Complexity Justification

Any violation of constitutional principles MUST be justified:
- Document in plan.md "Complexity Tracking" section
- Explain why needed
- Explain why simpler alternatives were rejected
- Obtain user approval
- Consider creating an ADR for the decision

## Governance

**Authority**: This constitution is the authoritative governance document for the Evolution of Todo project.

**Scope**: All agents, all phases, all features, all code.

**Enforcement**:
- All pull requests MUST verify constitutional compliance
- All specifications MUST include Constitution Check section
- All plans MUST validate against constitutional principles
- Agents MUST refuse non-compliant requests and cite relevant principle

**Review Cycle**: Constitution reviewed at phase boundaries (before starting new phase).

**Runtime Guidance**: Agents follow `CLAUDE.md` for operational instructions; constitution defines strategic principles.

---

**Version**: 1.2.0 | **Ratified**: 2026-01-13 | **Last Amended**: 2026-02-08
