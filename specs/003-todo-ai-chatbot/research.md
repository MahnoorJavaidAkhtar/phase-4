# Research & Technology Decisions: Todo AI Chatbot

**Feature**: 003-todo-ai-chatbot | **Date**: 2026-01-24 | **Phase**: 0 (Research)

## Overview

This document captures technology research, decisions, rationale, and alternatives considered for implementing the Todo AI Chatbot feature. All decisions align with Phase III+ constitutional allowances and the approved feature specification.

---

## 1. OpenAI Agents SDK Integration Patterns

### Decision
Use OpenAI Agents SDK with **tool-based agent pattern** where the agent is configured with MCP tools as callable functions. The agent receives conversation history, interprets user intent, and autonomously selects and invokes appropriate tools.

### Rationale
- **Natural fit for MCP architecture**: Agents SDK natively supports tool calling, which maps directly to MCP tool invocation
- **Stateless execution**: Agent runs per-request with conversation history loaded from database
- **Intent interpretation**: Agent handles natural language understanding without custom NLP logic
- **Error handling**: Agent can gracefully handle tool failures and ask clarifying questions
- **Conversation context**: Agent maintains context within a single request by processing full message history

### Implementation Pattern
```python
from openai import OpenAI
from openai.agents import Agent

# Configure agent with MCP tools
agent = Agent(
    name="todo_assistant",
    instructions="You are a helpful todo list assistant...",
    tools=[add_task_tool, list_tasks_tool, complete_task_tool, update_task_tool, delete_task_tool],
    model="gpt-4"
)

# Execute with conversation history
response = agent.run(
    messages=conversation_history,  # Loaded from database
    user_id=user_id
)
```

### Alternatives Considered
1. **LangChain Agents**: More complex, additional abstraction layer, heavier dependencies
2. **Custom NLP + Rule-based routing**: Requires manual intent classification, less flexible, harder to maintain
3. **Fine-tuned model**: Expensive, requires training data, overkill for tool selection

### References
- OpenAI Agents SDK documentation: Tool-based agents
- Best practice: Keep agent instructions concise and tool-focused

---

## 2. Official MCP SDK Implementation for Python

### Decision
Use **Official MCP SDK for Python** to implement MCP server with standardized tool definitions. Each tool is a Python function decorated with MCP tool metadata.

### Rationale
- **Standardization**: Official SDK ensures compliance with MCP specification
- **Type safety**: SDK provides type hints and validation for tool inputs/outputs
- **Discoverability**: Tools are automatically discoverable by MCP clients
- **Documentation**: SDK generates tool documentation from function signatures and docstrings
- **Versioning**: SDK handles protocol versioning and compatibility

### Implementation Pattern
```python
from mcp import MCPServer, Tool

server = MCPServer()

@server.tool()
def add_task(user_id: str, title: str, description: str = "") -> dict:
    """Create a new task for the user.

    Args:
        user_id: User identifier
        title: Task title
        description: Optional task description

    Returns:
        dict with task_id, status, title
    """
    # Implementation
    pass
```

### Alternatives Considered
1. **Custom tool protocol**: Reinventing the wheel, no standardization, harder to integrate
2. **REST API only**: Loses MCP benefits (discoverability, type safety, standardization)
3. **GraphQL**: Overkill for simple CRUD operations, adds complexity

### References
- Official MCP SDK documentation
- MCP specification: Tool definition format

---

## 3. MCP Tool Specification Format

### Decision
Define MCP tools with **JSON Schema for parameters** and **structured return types**. Each tool includes:
- Name (snake_case)
- Description (natural language)
- Parameters (JSON Schema with types, required fields, descriptions)
- Return type (structured dict with consistent fields)

### Rationale
- **Type safety**: JSON Schema validates inputs before execution
- **Self-documenting**: Schema serves as API documentation
- **Agent compatibility**: OpenAI Agents SDK understands JSON Schema for tool calling
- **Error prevention**: Invalid inputs rejected before database operations
- **Consistency**: All tools follow same pattern for returns (task_id, status, title/message)

### Tool Return Format Standard
```python
# Success response
{
    "task_id": int,
    "status": "created" | "updated" | "completed" | "deleted",
    "title": str,
    "message": str  # Optional confirmation message
}

# Error response
{
    "error": str,
    "error_code": str,
    "details": dict  # Optional additional context
}
```

### Alternatives Considered
1. **Unstructured returns**: Harder for agent to parse, inconsistent responses
2. **Exception-based errors**: Doesn't work well with agent tool calling
3. **Verbose XML/SOAP**: Overkill, poor developer experience

### References
- JSON Schema specification
- OpenAI function calling documentation

---

## 4. Stateless Conversation Management Patterns

### Decision
Implement **database-backed conversation state** with the following pattern:
1. Receive request with optional conversation_id
2. If conversation_id provided, load conversation + messages from database
3. If no conversation_id, create new conversation record
4. Append user message to database
5. Execute agent with full message history
6. Append assistant response to database
7. Return response with conversation_id

### Rationale
- **Horizontal scalability**: Any server instance can handle any request
- **Resilience**: Server restarts don't lose conversation state
- **Conversation resumption**: Users can continue conversations across sessions
- **Debugging**: Full conversation history available for troubleshooting
- **Compliance**: Meets constitutional requirement for stateless services

### Database Schema Pattern
```
Conversation:
  - id (PK)
  - user_id (FK, indexed)
  - created_at
  - updated_at

Message:
  - id (PK)
  - conversation_id (FK, indexed)
  - user_id (FK, indexed)
  - role (enum: 'user' | 'assistant')
  - content (text)
  - created_at
```

### Query Optimization
- Index on (conversation_id, created_at) for efficient message retrieval
- Limit message history to last N messages (e.g., 50) to control context size
- Consider pagination for very long conversations

### Alternatives Considered
1. **In-memory sessions**: Violates stateless requirement, doesn't scale
2. **Redis cache**: Adds complexity, still needs database backup, eventual consistency issues
3. **JWT-encoded state**: Token size limits, security concerns, no server-side history

### References
- Stateless service design patterns
- Database indexing best practices for time-series data

---

## 5. OpenAI ChatKit Integration and Configuration

### Decision
Use **OpenAI ChatKit** as the frontend chat interface with the following configuration:
- Domain allowlist setup for production deployment
- Custom API endpoint pointing to our FastAPI backend
- Message streaming disabled initially (can enable later for better UX)
- User authentication handled externally (passed as user_id to backend)

### Rationale
- **Rapid development**: Pre-built chat UI components
- **OpenAI integration**: Native support for OpenAI-style message format
- **Customizable**: Can style and extend components
- **Production-ready**: Handles edge cases (network errors, retries, etc.)
- **Mobile-responsive**: Works on all devices

### Configuration Pattern
```typescript
// Frontend configuration
const chatConfig = {
  apiEndpoint: process.env.NEXT_PUBLIC_API_URL + '/api/{user_id}/chat',
  domainKey: process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY,
  headers: {
    'Authorization': `Bearer ${userToken}`
  }
}
```

### Domain Allowlist Setup
1. Deploy frontend to get production URL
2. Add domain to OpenAI platform settings
3. Obtain domain key
4. Configure in environment variables

### Alternatives Considered
1. **Custom React chat UI**: More work, reinventing the wheel, more bugs
2. **Other chat libraries (react-chat-widget, etc.)**: Less OpenAI integration, more configuration
3. **Plain HTML/CSS**: Poor UX, no mobile support, accessibility issues

### References
- OpenAI ChatKit documentation
- Domain allowlist configuration guide

---

## 6. Database Schema Design for Conversations and Messages

### Decision
Use **normalized relational schema** with three main tables:
- **tasks**: Existing from Phase II (user_id, id, title, description, completed, created_at, updated_at)
- **conversations**: New (id, user_id, created_at, updated_at)
- **messages**: New (id, conversation_id, user_id, role, content, created_at)

### Rationale
- **Data integrity**: Foreign keys enforce referential integrity
- **Query efficiency**: Proper indexing enables fast lookups
- **Scalability**: Normalized design handles growth well
- **Audit trail**: Full conversation history preserved
- **User isolation**: user_id on all tables ensures data separation

### Indexes
```sql
-- Conversations
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_updated_at ON conversations(updated_at DESC);

-- Messages
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id, created_at);
CREATE INDEX idx_messages_user_id ON messages(user_id);
```

### Constraints
- user_id NOT NULL on all tables
- conversation_id NOT NULL on messages
- role CHECK constraint ('user' or 'assistant')
- Cascade delete: Deleting conversation deletes messages

### Data Retention
- Conversations: Indefinite retention (per spec SC-010)
- Messages: Indefinite retention
- Consider archival strategy for conversations older than 1 year (future optimization)

### Alternatives Considered
1. **NoSQL (MongoDB)**: Loses relational integrity, harder to query, overkill for structured data
2. **Single messages table without conversations**: Harder to group messages, no conversation metadata
3. **Embedded messages in conversation JSON**: Poor query performance, no indexing, size limits

### References
- PostgreSQL indexing best practices
- SQLModel relationship patterns

---

## 7. Natural Language Intent Parsing Strategies

### Decision
**Delegate intent parsing to OpenAI Agents SDK** - no custom NLP required. The agent's language model handles:
- Intent classification (add, list, complete, update, delete)
- Entity extraction (task titles, descriptions, IDs)
- Ambiguity resolution (asking clarifying questions)
- Context understanding (references to previous messages)

### Rationale
- **Simplicity**: No custom NLP code to maintain
- **Accuracy**: GPT-4 excels at intent understanding
- **Flexibility**: Handles variations in phrasing naturally
- **Context-aware**: Understands pronouns and references
- **Multilingual potential**: Can extend to other languages easily

### Agent Instructions Pattern
```python
instructions = """
You are a helpful todo list assistant. Users can:
- Add tasks: "Add task to buy groceries"
- List tasks: "Show me my tasks", "What's pending?"
- Complete tasks: "Mark task 3 as complete", "I finished buying groceries"
- Update tasks: "Change task 1 to 'Call mom tonight'"
- Delete tasks: "Delete task 2", "Remove the meeting task"

Always confirm actions and provide friendly responses.
If a request is ambiguous, ask for clarification.
Use the provided tools to manage tasks.
"""
```

### Fallback Strategy
If agent cannot determine intent:
1. Agent asks clarifying question
2. If still unclear after 2 attempts, suggest listing tasks or provide help message

### Alternatives Considered
1. **spaCy/NLTK intent classification**: Custom code, training data needed, less accurate
2. **Regex pattern matching**: Brittle, doesn't handle variations, no context understanding
3. **Fine-tuned BERT model**: Expensive, requires training data, overkill

### References
- OpenAI Agents SDK: Writing effective instructions
- Prompt engineering best practices

---

## 8. Error Handling Patterns for AI Agent Failures

### Decision
Implement **layered error handling** with graceful degradation:

**Layer 1: Tool-level errors**
- Database errors → Return structured error to agent
- Validation errors → Return error with details
- Not found errors → Return error with suggestion

**Layer 2: Agent-level errors**
- Tool invocation failures → Agent retries or asks user for clarification
- API rate limits → Exponential backoff, inform user
- Timeout → Return partial response with error message

**Layer 3: API-level errors**
- Catch all exceptions → Return 500 with user-friendly message
- Log errors with context for debugging
- Never expose internal errors to users

### Rationale
- **User experience**: Users always get a response, never raw errors
- **Debugging**: Full error context logged for troubleshooting
- **Resilience**: System degrades gracefully under failure
- **Security**: Internal details not exposed to users

### Error Response Format
```python
# User-facing error
{
    "conversation_id": int,
    "response": "I'm sorry, I encountered an error. Please try again.",
    "error": {
        "message": "Service temporarily unavailable",
        "code": "SERVICE_ERROR",
        "retry_after": 30  # seconds
    }
}
```

### Logging Pattern
```python
import logging
logger = logging.getLogger(__name__)

try:
    result = tool_function()
except DatabaseError as e:
    logger.error(f"Database error in {tool_name}", exc_info=True, extra={
        "user_id": user_id,
        "tool": tool_name,
        "params": params
    })
    return {"error": "Unable to complete operation", "error_code": "DB_ERROR"}
```

### Alternatives Considered
1. **Fail fast**: Poor UX, users see raw errors
2. **Silent failures**: Users confused, no feedback
3. **Retry everything**: Can cause cascading failures, slow responses

### References
- FastAPI error handling documentation
- Structured logging best practices

---

## Technology Stack Summary

### Backend
- **Language**: Python 3.11+
- **Framework**: FastAPI
- **AI**: OpenAI Agents SDK
- **MCP**: Official MCP SDK for Python
- **Database**: PostgreSQL (Neon Serverless)
- **ORM**: SQLModel
- **Migrations**: Alembic
- **Logging**: Python logging with structured output

### Frontend
- **Framework**: Next.js 14+ (App Router)
- **Language**: TypeScript
- **UI**: OpenAI ChatKit
- **Styling**: TailwindCSS
- **HTTP Client**: fetch API or axios

### Infrastructure
- **Database**: Neon Serverless PostgreSQL
- **Deployment**: Vercel (frontend), Vercel Serverless Functions or similar (backend)
- **Environment**: .env files for configuration
- **Authentication**: External (user_id passed to API)

### Development Tools
- **Linting**: ruff (Python), eslint (TypeScript)
- **Formatting**: black (Python), prettier (TypeScript)
- **Type Checking**: mypy (Python), tsc (TypeScript)
- **Testing**: pytest (Python), Jest (TypeScript) - optional

---

## Next Steps

With research complete, proceed to **Phase 1: Design & Contracts**:
1. Generate data-model.md with detailed database schema
2. Create contracts/mcp-tools.yaml with MCP tool specifications
3. Create contracts/api-endpoints.yaml with REST API specification
4. Generate quickstart.md with setup instructions
5. Update agent context with new technologies

All technology decisions are now resolved and documented. Implementation can proceed with confidence.
