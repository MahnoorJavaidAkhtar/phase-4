# Data Model: Todo AI Chatbot

**Feature**: 003-todo-ai-chatbot | **Date**: 2026-01-24 | **Phase**: 1 (Design)

## Overview

This document defines the database schema for the Todo AI Chatbot feature. The schema extends the existing Phase II Task model with new Conversation and Message entities to support stateless conversation management.

---

## Entity Relationship Diagram

```
User (external)
  |
  +-- 1:N --> Task
  |
  +-- 1:N --> Conversation
                |
                +-- 1:N --> Message
```

**Key Relationships**:
- One User has many Tasks
- One User has many Conversations
- One Conversation has many Messages
- Messages reference both Conversation and User for data isolation

---

## Entities

### 1. Task (Existing from Phase II)

**Purpose**: Represents a todo item that users can create, update, complete, and delete.

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Unique task identifier |
| user_id | String | NOT NULL, INDEXED | User who owns this task |
| title | String(200) | NOT NULL | Task title |
| description | Text | NULLABLE | Optional detailed description |
| completed | Boolean | NOT NULL, DEFAULT FALSE | Completion status |
| created_at | Timestamp | NOT NULL, DEFAULT NOW() | When task was created |
| updated_at | Timestamp | NOT NULL, DEFAULT NOW(), ON UPDATE NOW() | When task was last modified |

**Indexes**:
- PRIMARY KEY (id)
- INDEX idx_task_user_id (user_id)
- INDEX idx_task_user_completed (user_id, completed) - for filtering by status
- INDEX idx_task_created_at (created_at DESC) - for sorting

**Validation Rules**:
- title: 1-200 characters, non-empty after trim
- description: 0-2000 characters
- user_id: Must be valid user identifier (validated by application)

**State Transitions**:
- Created → Pending (completed=false)
- Pending → Completed (completed=true)
- Completed → Pending (can be uncompleted)
- Any state → Deleted (soft delete or hard delete)

---

### 2. Conversation (New for Phase III)

**Purpose**: Represents a chat session between a user and the AI assistant. Groups related messages together and tracks conversation metadata.

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Unique conversation identifier |
| user_id | String | NOT NULL, INDEXED | User who owns this conversation |
| created_at | Timestamp | NOT NULL, DEFAULT NOW() | When conversation started |
| updated_at | Timestamp | NOT NULL, DEFAULT NOW(), ON UPDATE NOW() | When conversation was last active |

**Indexes**:
- PRIMARY KEY (id)
- INDEX idx_conversation_user_id (user_id)
- INDEX idx_conversation_updated_at (updated_at DESC) - for recent conversations
- INDEX idx_conversation_user_updated (user_id, updated_at DESC) - composite for user's recent conversations

**Validation Rules**:
- user_id: Must be valid user identifier (validated by application)

**Lifecycle**:
- Created when user sends first message without conversation_id
- Updated_at refreshed on every new message
- Never deleted (indefinite retention per spec SC-010)
- Consider archival strategy for conversations inactive >1 year (future optimization)

---

### 3. Message (New for Phase III)

**Purpose**: Represents a single message in a conversation, either from the user or the AI assistant. Stores the full conversation history for context and debugging.

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Unique message identifier |
| conversation_id | Integer | NOT NULL, FOREIGN KEY → conversations(id), INDEXED | Conversation this message belongs to |
| user_id | String | NOT NULL, INDEXED | User who owns this conversation (denormalized for isolation) |
| role | Enum('user', 'assistant') | NOT NULL | Who sent this message |
| content | Text | NOT NULL | Message content (user input or assistant response) |
| created_at | Timestamp | NOT NULL, DEFAULT NOW() | When message was sent |

**Indexes**:
- PRIMARY KEY (id)
- INDEX idx_message_conversation_created (conversation_id, created_at) - for retrieving conversation history in order
- INDEX idx_message_user_id (user_id) - for user data isolation queries

**Foreign Keys**:
- conversation_id REFERENCES conversations(id) ON DELETE CASCADE
  - Deleting a conversation deletes all its messages

**Validation Rules**:
- content: 1-10000 characters, non-empty after trim
- role: Must be 'user' or 'assistant'
- user_id: Must match conversation's user_id (enforced by application)

**Ordering**:
- Messages ordered by created_at ASC within a conversation
- Conversation history loaded as: SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC

---

## SQLModel Definitions

### Task Model (Existing)

```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False)
    title: str = Field(max_length=200, nullable=False)
    description: Optional[str] = Field(default="", max_length=2000)
    completed: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "completed": False
            }
        }
```

### Conversation Model (New)

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, List

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship to messages
    messages: List["Message"] = Relationship(back_populates="conversation", cascade_delete=True)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "created_at": "2026-01-24T10:00:00Z",
                "updated_at": "2026-01-24T10:05:00Z"
            }
        }
```

### Message Model (New)

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversations.id", index=True, nullable=False)
    user_id: str = Field(index=True, nullable=False)
    role: MessageRole = Field(nullable=False)
    content: str = Field(max_length=10000, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship to conversation
    conversation: Optional[Conversation] = Relationship(back_populates="messages")

    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": 1,
                "user_id": "user123",
                "role": "user",
                "content": "Add a task to buy groceries",
                "created_at": "2026-01-24T10:00:00Z"
            }
        }
```

---

## Database Migrations

### Migration 1: Create Conversations Table

```sql
-- Migration: 001_create_conversations.sql
CREATE TABLE conversations (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_conversation_user_id ON conversations(user_id);
CREATE INDEX idx_conversation_updated_at ON conversations(updated_at DESC);
CREATE INDEX idx_conversation_user_updated ON conversations(user_id, updated_at DESC);

-- Trigger to auto-update updated_at
CREATE OR REPLACE FUNCTION update_conversation_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_conversation_updated_at
BEFORE UPDATE ON conversations
FOR EACH ROW
EXECUTE FUNCTION update_conversation_updated_at();
```

### Migration 2: Create Messages Table

```sql
-- Migration: 002_create_messages.sql
CREATE TYPE message_role AS ENUM ('user', 'assistant');

CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id VARCHAR(255) NOT NULL,
    role message_role NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_message_conversation_created ON messages(conversation_id, created_at);
CREATE INDEX idx_message_user_id ON messages(user_id);

-- Check constraint for content length
ALTER TABLE messages ADD CONSTRAINT check_content_length
CHECK (LENGTH(content) > 0 AND LENGTH(content) <= 10000);
```

---

## Query Patterns

### 1. Create New Conversation

```python
conversation = Conversation(user_id=user_id)
session.add(conversation)
session.commit()
session.refresh(conversation)
return conversation.id
```

### 2. Load Conversation History

```python
# Get conversation with messages
conversation = session.get(Conversation, conversation_id)
if not conversation or conversation.user_id != user_id:
    raise NotFoundError("Conversation not found")

# Get messages ordered by time
messages = session.exec(
    select(Message)
    .where(Message.conversation_id == conversation_id)
    .order_by(Message.created_at.asc())
).all()

return [{"role": m.role, "content": m.content} for m in messages]
```

### 3. Add Message to Conversation

```python
# Add user message
user_message = Message(
    conversation_id=conversation_id,
    user_id=user_id,
    role=MessageRole.USER,
    content=user_input
)
session.add(user_message)

# Update conversation timestamp
conversation.updated_at = datetime.utcnow()

session.commit()
```

### 4. Get User's Recent Conversations

```python
conversations = session.exec(
    select(Conversation)
    .where(Conversation.user_id == user_id)
    .order_by(Conversation.updated_at.desc())
    .limit(10)
).all()
```

### 5. Get Tasks for User (Existing)

```python
# All tasks
tasks = session.exec(
    select(Task)
    .where(Task.user_id == user_id)
    .order_by(Task.created_at.desc())
).all()

# Pending tasks only
pending_tasks = session.exec(
    select(Task)
    .where(Task.user_id == user_id, Task.completed == False)
    .order_by(Task.created_at.desc())
).all()
```

---

## Data Isolation & Security

### User Data Isolation
- All queries MUST filter by user_id
- Never expose data across users
- Validate user_id on every request (from auth token)

### Query Safety Pattern
```python
def get_conversation(session: Session, conversation_id: int, user_id: str) -> Conversation:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise NotFoundError("Conversation not found")
    if conversation.user_id != user_id:
        raise ForbiddenError("Access denied")
    return conversation
```

### Input Validation
- Sanitize all user inputs before storing
- Validate string lengths
- Escape special characters for SQL injection prevention (handled by SQLModel)
- Validate enum values (role must be 'user' or 'assistant')

---

## Performance Considerations

### Conversation History Limits
- Load last 50 messages by default (configurable)
- Implement pagination for very long conversations
- Consider summarization for conversations >100 messages (future optimization)

### Database Connection Pooling
- Use connection pool (e.g., 10-20 connections)
- Set appropriate timeouts
- Handle connection failures gracefully

### Query Optimization
- Use prepared statements (SQLModel handles this)
- Batch inserts when possible
- Use indexes for all WHERE and ORDER BY clauses

### Monitoring
- Track query execution times
- Alert on slow queries (>500ms)
- Monitor connection pool utilization

---

## Future Enhancements

### Potential Schema Extensions (Out of Scope for Phase III)
- **Message metadata**: Store tool_calls, tokens_used, model_version
- **Conversation tags**: Categorize conversations by topic
- **Message reactions**: User feedback on assistant responses
- **Conversation summaries**: Auto-generated summaries for long conversations
- **Soft deletes**: Add deleted_at column for conversation/message recovery

### Archival Strategy (Future)
- Archive conversations inactive >1 year to separate table
- Maintain indexes on active data only
- Provide "load archived conversation" feature

---

## Validation Checklist

- [x] All entities have primary keys
- [x] All foreign keys defined with proper constraints
- [x] All user_id fields indexed for data isolation
- [x] Timestamps on all entities for audit trail
- [x] Proper indexes for common query patterns
- [x] Validation rules documented
- [x] SQLModel definitions provided
- [x] Migration scripts provided
- [x] Query patterns documented
- [x] Security considerations addressed
- [x] Performance considerations documented

**Status**: ✅ Data model complete and ready for implementation
