# Tasks: Todo AI Chatbot

**Input**: Design documents from `/specs/003-todo-ai-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL - not explicitly requested in the feature specification per constitution testing policy.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`
- **Frontend**: `frontend/src/`, `frontend/tests/`
- Paths follow web application structure from plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend directory structure: backend/src/{models,mcp/tools,agents,api/routes,database/migrations}
- [x] T002 Create frontend directory structure: frontend/src/{app,components,services,types}
- [x] T003 [P] Initialize Python project with requirements.txt in backend/
- [x] T004 [P] Initialize Next.js project with package.json in frontend/
- [x] T005 [P] Create backend/.env.example with DATABASE_URL, OPENAI_API_KEY, CORS_ORIGINS
- [x] T006 [P] Create frontend/.env.local.example with NEXT_PUBLIC_API_URL, NEXT_PUBLIC_OPENAI_DOMAIN_KEY
- [x] T007 [P] Configure Python linting (ruff) and formatting (black) in backend/
- [x] T008 [P] Configure TypeScript linting (eslint) and formatting (prettier) in frontend/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & Models

- [ ] T009 Setup database connection in backend/src/database/connection.py with SQLModel engine
- [ ] T010 Initialize Alembic for migrations in backend/
- [ ] T011 [P] Create Task model in backend/src/models/task.py (existing from Phase II)
- [ ] T012 [P] Create Conversation model in backend/src/models/conversation.py with user_id, timestamps
- [ ] T013 [P] Create Message model in backend/src/models/message.py with conversation_id, user_id, role, content
- [ ] T014 [P] Create MessageRole enum in backend/src/models/message.py with USER and ASSISTANT values
- [ ] T015 Generate Alembic migration for conversations table in backend/src/database/migrations/
- [ ] T016 Generate Alembic migration for messages table in backend/src/database/migrations/
- [ ] T017 Run database migrations to create tables

### MCP Server Setup

- [ ] T018 Create MCP server initialization in backend/src/mcp/server.py with Official MCP SDK
- [ ] T019 Create base MCP tool structure with error handling utilities in backend/src/mcp/tools/__init__.py
- [ ] T020 Implement user data isolation validation helper in backend/src/mcp/tools/__init__.py

### Agent Configuration

- [ ] T021 Create chat agent configuration in backend/src/agents/chat_agent.py with OpenAI Agents SDK
- [ ] T022 Define agent instructions for todo assistant in backend/src/agents/chat_agent.py
- [ ] T023 Implement agent execution function with conversation history in backend/src/agents/chat_agent.py

### API Infrastructure

- [ ] T024 Create FastAPI application in backend/src/main.py with CORS configuration
- [ ] T025 Create database session dependency in backend/src/api/dependencies.py
- [ ] T026 Create user authentication validation dependency in backend/src/api/dependencies.py
- [ ] T027 Create chat route structure in backend/src/api/routes/chat.py with POST /api/{user_id}/chat endpoint
- [ ] T028 Implement conversation management (create/load) in backend/src/api/routes/chat.py
- [ ] T029 Implement message persistence (save user/assistant messages) in backend/src/api/routes/chat.py
- [ ] T030 Implement error handling middleware in backend/src/main.py

### Frontend Infrastructure

- [ ] T031 Create Next.js app layout in frontend/src/app/layout.tsx
- [ ] T032 Create main chat page in frontend/src/app/page.tsx
- [ ] T033 Create chat API client in frontend/src/services/chatApi.ts with POST /api/{user_id}/chat
- [ ] T034 Create TypeScript types for chat messages in frontend/src/types/chat.ts
- [ ] T035 Install and configure OpenAI ChatKit in frontend/

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create Tasks Through Natural Language (Priority: P1) 🎯 MVP

**Goal**: Users can add new tasks to their todo list by describing them in natural language

**Independent Test**: Send message "Add a task to buy groceries" and verify task is created with title "Buy groceries" and bot confirms

### Implementation for User Story 1

- [ ] T036 [P] [US1] Implement add_task MCP tool in backend/src/mcp/tools/add_task.py with user_id, title, description parameters
- [ ] T037 [P] [US1] Add input validation for task title (1-200 chars) in backend/src/mcp/tools/add_task.py
- [ ] T038 [P] [US1] Add input validation for task description (0-2000 chars) in backend/src/mcp/tools/add_task.py
- [ ] T039 [US1] Implement database insert for new task in backend/src/mcp/tools/add_task.py
- [ ] T040 [US1] Return structured response with task_id, status, title, message in backend/src/mcp/tools/add_task.py
- [ ] T041 [US1] Register add_task tool with MCP server in backend/src/mcp/server.py
- [ ] T042 [US1] Register add_task tool with chat agent in backend/src/agents/chat_agent.py
- [ ] T043 [US1] Add error handling for duplicate/invalid tasks in backend/src/mcp/tools/add_task.py
- [ ] T044 [US1] Add logging for task creation operations in backend/src/mcp/tools/add_task.py

**Checkpoint**: User Story 1 complete - users can create tasks through natural language

---

## Phase 4: User Story 2 - View and Query Tasks (Priority: P1)

**Goal**: Users can ask to see their tasks with filtering (all, pending, completed)

**Independent Test**: Create several tasks, then ask "Show me my tasks" and verify all tasks are displayed with status

### Implementation for User Story 2

- [ ] T045 [P] [US2] Implement list_tasks MCP tool in backend/src/mcp/tools/list_tasks.py with user_id, status parameters
- [ ] T046 [P] [US2] Add status filter validation (all, pending, completed) in backend/src/mcp/tools/list_tasks.py
- [ ] T047 [US2] Implement database query for all tasks in backend/src/mcp/tools/list_tasks.py
- [ ] T048 [US2] Implement database query for pending tasks in backend/src/mcp/tools/list_tasks.py
- [ ] T049 [US2] Implement database query for completed tasks in backend/src/mcp/tools/list_tasks.py
- [ ] T050 [US2] Return structured response with tasks array, count, status in backend/src/mcp/tools/list_tasks.py
- [ ] T051 [US2] Register list_tasks tool with MCP server in backend/src/mcp/server.py
- [ ] T052 [US2] Register list_tasks tool with chat agent in backend/src/agents/chat_agent.py
- [ ] T053 [US2] Add handling for empty task list in backend/src/mcp/tools/list_tasks.py
- [ ] T054 [US2] Add logging for task list operations in backend/src/mcp/tools/list_tasks.py

**Checkpoint**: User Stories 1 AND 2 complete - users can create and view tasks

---

## Phase 5: User Story 3 - Mark Tasks Complete (Priority: P1)

**Goal**: Users can mark tasks as complete using natural language (by ID or description)

**Independent Test**: Create task, then say "Mark task 1 as complete" and verify task status changes to completed

### Implementation for User Story 3

- [ ] T055 [P] [US3] Implement complete_task MCP tool in backend/src/mcp/tools/complete_task.py with user_id, task_id parameters
- [ ] T056 [P] [US3] Add task existence validation in backend/src/mcp/tools/complete_task.py
- [ ] T057 [P] [US3] Add user ownership validation in backend/src/mcp/tools/complete_task.py
- [ ] T058 [US3] Implement database update to set completed=true in backend/src/mcp/tools/complete_task.py
- [ ] T059 [US3] Return structured response with task_id, status, title, message in backend/src/mcp/tools/complete_task.py
- [ ] T060 [US3] Register complete_task tool with MCP server in backend/src/mcp/server.py
- [ ] T061 [US3] Register complete_task tool with chat agent in backend/src/agents/chat_agent.py
- [ ] T062 [US3] Add error handling for already completed tasks in backend/src/mcp/tools/complete_task.py
- [ ] T063 [US3] Add error handling for non-existent tasks in backend/src/mcp/tools/complete_task.py
- [ ] T064 [US3] Add logging for task completion operations in backend/src/mcp/tools/complete_task.py

**Checkpoint**: User Stories 1, 2, AND 3 complete - core task management workflow functional

---

## Phase 6: User Story 4 - Update Task Details (Priority: P2)

**Goal**: Users can modify existing tasks by changing title or description

**Independent Test**: Create task, then say "Change task 1 to 'Call mom tonight'" and verify task title updates

### Implementation for User Story 4

- [ ] T065 [P] [US4] Implement update_task MCP tool in backend/src/mcp/tools/update_task.py with user_id, task_id, title, description parameters
- [ ] T066 [P] [US4] Add validation that at least one of title or description is provided in backend/src/mcp/tools/update_task.py
- [ ] T067 [P] [US4] Add task existence validation in backend/src/mcp/tools/update_task.py
- [ ] T068 [P] [US4] Add user ownership validation in backend/src/mcp/tools/update_task.py
- [ ] T069 [US4] Implement database update for task title in backend/src/mcp/tools/update_task.py
- [ ] T070 [US4] Implement database update for task description in backend/src/mcp/tools/update_task.py
- [ ] T071 [US4] Update updated_at timestamp in backend/src/mcp/tools/update_task.py
- [ ] T072 [US4] Return structured response with task_id, status, title, message in backend/src/mcp/tools/update_task.py
- [ ] T073 [US4] Register update_task tool with MCP server in backend/src/mcp/server.py
- [ ] T074 [US4] Register update_task tool with chat agent in backend/src/agents/chat_agent.py
- [ ] T075 [US4] Add error handling for non-existent tasks in backend/src/mcp/tools/update_task.py
- [ ] T076 [US4] Add logging for task update operations in backend/src/mcp/tools/update_task.py

**Checkpoint**: User Stories 1-4 complete - users can create, view, complete, and update tasks

---

## Phase 7: User Story 5 - Delete Tasks (Priority: P2)

**Goal**: Users can remove tasks from their list using natural language

**Independent Test**: Create task, then say "Delete task 1" and verify task is removed

### Implementation for User Story 5

- [ ] T077 [P] [US5] Implement delete_task MCP tool in backend/src/mcp/tools/delete_task.py with user_id, task_id parameters
- [ ] T078 [P] [US5] Add task existence validation in backend/src/mcp/tools/delete_task.py
- [ ] T079 [P] [US5] Add user ownership validation in backend/src/mcp/tools/delete_task.py
- [ ] T080 [US5] Implement database delete for task in backend/src/mcp/tools/delete_task.py
- [ ] T081 [US5] Return structured response with task_id, status, title, message in backend/src/mcp/tools/delete_task.py
- [ ] T082 [US5] Register delete_task tool with MCP server in backend/src/mcp/server.py
- [ ] T083 [US5] Register delete_task tool with chat agent in backend/src/agents/chat_agent.py
- [ ] T084 [US5] Add error handling for non-existent tasks in backend/src/mcp/tools/delete_task.py
- [ ] T085 [US5] Add logging for task deletion operations in backend/src/mcp/tools/delete_task.py

**Checkpoint**: User Stories 1-5 complete - full CRUD operations on tasks available

---

## Phase 8: User Story 6 - Maintain Conversation Context (Priority: P3)

**Goal**: Chatbot maintains conversation history across sessions for context

**Independent Test**: Have conversation, close chat, reopen, and verify bot remembers previous context

### Implementation for User Story 6

- [ ] T086 [P] [US6] Implement conversation history loading in backend/src/api/routes/chat.py
- [ ] T087 [P] [US6] Add message history limit (last 50 messages) in backend/src/api/routes/chat.py
- [ ] T088 [US6] Implement conversation resumption logic in backend/src/api/routes/chat.py
- [ ] T089 [US6] Add conversation_id validation and ownership check in backend/src/api/routes/chat.py
- [ ] T090 [US6] Update agent to use full conversation history for context in backend/src/agents/chat_agent.py
- [ ] T091 [US6] Add conversation updated_at timestamp refresh in backend/src/api/routes/chat.py
- [ ] T092 [US6] Implement error handling for invalid conversation_id in backend/src/api/routes/chat.py
- [ ] T093 [US6] Add logging for conversation operations in backend/src/api/routes/chat.py

**Checkpoint**: User Stories 1-6 complete - conversation context maintained across sessions

---

## Phase 9: User Story 7 - Handle Ambiguous Requests Gracefully (Priority: P3)

**Goal**: Chatbot asks clarifying questions for ambiguous requests

**Independent Test**: Send ambiguous command like "Delete that task" with multiple tasks and verify bot asks for clarification

### Implementation for User Story 7

- [ ] T094 [P] [US7] Enhance agent instructions to ask clarifying questions in backend/src/agents/chat_agent.py
- [ ] T095 [P] [US7] Add examples of ambiguous scenarios to agent instructions in backend/src/agents/chat_agent.py
- [ ] T096 [US7] Implement agent response validation for ambiguity detection in backend/src/agents/chat_agent.py
- [ ] T097 [US7] Add fallback responses for unclear intents in backend/src/agents/chat_agent.py
- [ ] T098 [US7] Test agent behavior with ambiguous inputs and refine instructions in backend/src/agents/chat_agent.py

**Checkpoint**: All user stories complete - full chatbot functionality implemented

---

## Phase 10: Frontend Integration

**Purpose**: Connect frontend ChatKit to backend API

- [ ] T099 [P] Implement ChatInterface component in frontend/src/components/ChatInterface.tsx with OpenAI ChatKit
- [ ] T100 [P] Configure ChatKit with backend API endpoint in frontend/src/components/ChatInterface.tsx
- [ ] T101 [P] Add user authentication token handling in frontend/src/components/ChatInterface.tsx
- [ ] T102 [P] Implement error handling for API failures in frontend/src/components/ChatInterface.tsx
- [ ] T103 [P] Add loading states for chat responses in frontend/src/components/ChatInterface.tsx
- [ ] T104 Integrate ChatInterface into main page in frontend/src/app/page.tsx
- [ ] T105 [P] Add styling with TailwindCSS in frontend/src/components/ChatInterface.tsx
- [ ] T106 [P] Implement conversation persistence (save conversation_id) in frontend/src/components/ChatInterface.tsx
- [ ] T107 [P] Add optional TaskList component for displaying tasks in frontend/src/components/TaskList.tsx

---

## Phase 11: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T108 [P] Add comprehensive error logging across all MCP tools in backend/src/mcp/tools/
- [ ] T109 [P] Add input sanitization for all user inputs in backend/src/mcp/tools/
- [ ] T110 [P] Implement rate limiting on chat endpoint in backend/src/api/routes/chat.py
- [ ] T111 [P] Add request/response logging middleware in backend/src/main.py
- [ ] T112 [P] Create API documentation with FastAPI auto-docs in backend/src/main.py
- [ ] T113 [P] Add health check endpoint in backend/src/main.py
- [ ] T114 [P] Optimize database queries with proper indexing verification
- [ ] T115 [P] Add environment variable validation on startup in backend/src/main.py
- [ ] T116 [P] Create deployment documentation in specs/003-todo-ai-chatbot/deployment.md
- [ ] T117 Validate quickstart.md instructions by following setup steps
- [ ] T118 [P] Add security headers (CORS, CSP) in backend/src/main.py
- [ ] T119 [P] Implement graceful shutdown handling in backend/src/main.py

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-9)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Frontend Integration (Phase 10)**: Can start after Foundational, proceeds in parallel with user stories
- **Polish (Phase 11)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 3 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 4 (P2)**: Can start after Foundational - No dependencies on other stories
- **User Story 5 (P2)**: Can start after Foundational - No dependencies on other stories
- **User Story 6 (P3)**: Can start after Foundational - Enhances all stories with context
- **User Story 7 (P3)**: Can start after Foundational - Enhances all stories with better UX

### Within Each User Story

- MCP tool implementation before registration
- Tool registration before agent can use it
- Backend complete before frontend integration
- Core implementation before error handling and logging

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tasks within a user story marked [P] can run in parallel
- Frontend integration can proceed in parallel with user story implementation

---

## Parallel Example: User Story 1

```bash
# Launch all parallel tasks for User Story 1 together:
Task T036: "Implement add_task MCP tool in backend/src/mcp/tools/add_task.py"
Task T037: "Add input validation for task title in backend/src/mcp/tools/add_task.py"
Task T038: "Add input validation for task description in backend/src/mcp/tools/add_task.py"

# Then sequential tasks:
Task T039: "Implement database insert" (depends on T036-T038)
Task T040: "Return structured response" (depends on T039)
# ... and so on
```

---

## Implementation Strategy

### MVP First (User Stories 1, 2, 3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Create Tasks)
4. Complete Phase 4: User Story 2 (View Tasks)
5. Complete Phase 5: User Story 3 (Complete Tasks)
6. Complete Phase 10: Frontend Integration
7. **STOP and VALIDATE**: Test core workflow independently
8. Deploy/demo if ready

**MVP Delivers**: Users can create, view, and complete tasks through natural language chat

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo (MVP!)
5. Add User Story 4 → Test independently → Deploy/Demo
6. Add User Story 5 → Test independently → Deploy/Demo
7. Add User Story 6 → Test independently → Deploy/Demo
8. Add User Story 7 → Test independently → Deploy/Demo
9. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Create Tasks)
   - Developer B: User Story 2 (View Tasks)
   - Developer C: User Story 3 (Complete Tasks)
   - Developer D: Frontend Integration
3. Stories complete and integrate independently
4. Continue with P2 and P3 stories in parallel

---

## Task Summary

**Total Tasks**: 119
**Setup Tasks**: 8 (T001-T008)
**Foundational Tasks**: 27 (T009-T035)
**User Story 1 Tasks**: 9 (T036-T044)
**User Story 2 Tasks**: 10 (T045-T054)
**User Story 3 Tasks**: 10 (T055-T064)
**User Story 4 Tasks**: 12 (T065-T076)
**User Story 5 Tasks**: 9 (T077-T085)
**User Story 6 Tasks**: 8 (T086-T093)
**User Story 7 Tasks**: 5 (T094-T098)
**Frontend Integration Tasks**: 9 (T099-T107)
**Polish Tasks**: 12 (T108-T119)

**Parallel Opportunities**: 58 tasks marked [P] can run in parallel within their phase

**MVP Scope**: Phases 1-5 + Phase 10 (53 tasks) delivers core functionality

**Independent Test Criteria**:
- US1: Create task via "Add a task to buy groceries" → verify task created
- US2: List tasks via "Show me my tasks" → verify tasks displayed
- US3: Complete task via "Mark task 1 as complete" → verify status changed
- US4: Update task via "Change task 1 to 'New title'" → verify title updated
- US5: Delete task via "Delete task 1" → verify task removed
- US6: Resume conversation → verify context maintained
- US7: Send ambiguous request → verify clarification asked

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Tests are OPTIONAL - not included per constitution policy (no tests requested in spec)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All MCP tools follow consistent pattern: validation → database operation → structured response → error handling → logging
