# Todo AI Chatbot - Phase 3

AI-powered chatbot for managing todos through natural language conversation.

## Features

- **Natural Language Interface**: Manage tasks using conversational language
- **5 Core Operations**:
  - Add tasks: "Add a task to buy groceries"
  - List tasks: "Show me my tasks" or "What's pending?"
  - Complete tasks: "Mark task 1 as complete"
  - Update tasks: "Change task 2 to 'Call mom tonight'"
  - Delete tasks: "Delete task 3"
- **Conversation History**: Maintains context across messages
- **Real-time Chat UI**: Built with Next.js and TailwindCSS

## Architecture

- **Backend**: FastAPI with Python 3.11+
- **Frontend**: Next.js 14 with TypeScript
- **Database**: PostgreSQL (Neon Serverless)
- **AI**: OpenAI GPT-4 with function calling
- **MCP Tools**: Standardized tool interface for AI agents

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL database (Neon recommended)
- OpenAI API key

## Setup Instructions

### 1. Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your DATABASE_URL and OPENAI_API_KEY

# Run migrations
python -m alembic upgrade head

# Start backend server
uvicorn backend.src.main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.local.example .env.local
# Edit .env.local if needed (default: http://localhost:8000)

# Start frontend development server
npm run dev
```

### 3. Access the Application

Open http://localhost:3000 in your browser.

## API Endpoints

### Chat Endpoint
```
POST /api/{user_id}/chat
```

**Request Body:**
```json
{
  "conversation_id": 1,  // optional, omit for new conversation
  "message": "Add a task to buy groceries"
}
```

**Response:**
```json
{
  "conversation_id": 1,
  "response": "I've added the task 'Buy groceries' to your list.",
  "tool_calls": [
    {
      "tool": "add_task",
      "parameters": {
        "title": "Buy groceries"
      }
    }
  ]
}
```

## MCP Tools

All tools are automatically registered with the MCP server:

1. **add_task**: Create new tasks
2. **list_tasks**: View tasks with filtering (all/pending/completed)
3. **complete_task**: Mark tasks as done
4. **update_task**: Modify task title/description
5. **delete_task**: Remove tasks permanently

## Development

### Backend Structure
```
backend/
├── src/
│   ├── models/          # SQLModel database models
│   ├── mcp/
│   │   ├── server.py    # MCP server initialization
│   │   └── tools/       # MCP tool implementations
│   ├── agents/          # OpenAI agent configuration
│   ├── api/
│   │   ├── routes/      # FastAPI routes
│   │   └── dependencies.py
│   └── database/        # Database connection
└── alembic/             # Database migrations
```

### Frontend Structure
```
frontend/
├── src/
│   ├── app/             # Next.js app router
│   ├── components/      # React components
│   ├── services/        # API clients
│   └── types/           # TypeScript types
```

## Important Notes

### OpenAI API Key
⚠️ **CRITICAL**: You must provide a valid OpenAI API key in `backend/.env`:
- Get your key from: https://platform.openai.com/api-keys
- OpenAI keys start with `sk-`
- The key provided earlier (`AIzaSy...`) is a Google API key and won't work

### Authentication
The current implementation uses placeholder authentication (`demo-user` / `demo-token`).
For production, implement proper JWT-based authentication.

### Database
The application uses PostgreSQL. Update `DATABASE_URL` in `backend/.env` with your connection string.

## Testing

Try these example commands in the chat:
- "Add a task to buy groceries"
- "Show me all my tasks"
- "What tasks are pending?"
- "Mark task 1 as complete"
- "Update task 2 to 'Call mom at 5pm'"
- "Delete task 3"

## Troubleshooting

### Backend won't start
- Check that `OPENAI_API_KEY` is set correctly in `.env`
- Verify database connection with `DATABASE_URL`
- Run migrations: `python -m alembic upgrade head`

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `frontend/.env.local`
- Verify CORS settings in `backend/.env`

### Chat not responding
- Check backend logs for errors
- Verify OpenAI API key is valid
- Ensure database tables exist (run migrations)

## License

MIT
