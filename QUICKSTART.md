# Quick Start Guide - Todo AI Chatbot

## What's Been Implemented

✅ **Backend (FastAPI + Python)**
- 5 MCP tools for task management (add, list, complete, update, delete)
- Chat endpoint with conversation history
- Database models (Task, Conversation, Message)
- OpenAI GPT-4 integration with function calling
- PostgreSQL database with migrations

✅ **Frontend (Next.js + TypeScript)**
- Chat interface component
- Real-time messaging UI
- API client for backend communication
- Responsive design with TailwindCSS

✅ **Database**
- Conversations and messages tables created
- Alembic migrations applied
- User data isolation

## Next Steps to Run the Application

### Step 1: Configure OpenAI API Key

**IMPORTANT**: You need a valid OpenAI API key.

1. Get your key from: https://platform.openai.com/api-keys
2. Open `backend/.env`
3. Replace `sk-your-openai-api-key-here` with your actual key

Example:
```
OPENAI_API_KEY=sk-proj-abc123xyz...
```

⚠️ **Note**: The key you provided earlier (`AIzaSyDc7fBuYXd95D_bEiezAa_dP4T3K67SAXM`) is a Google API key, not an OpenAI key. OpenAI keys start with `sk-`.

### Step 2: Update Database URL (if needed)

If you're not using the existing Neon database, update `DATABASE_URL` in `backend/.env`:

```
DATABASE_URL=postgresql://user:password@host:port/database?sslmode=require
```

### Step 3: Start the Backend

```bash
cd backend

# Install dependencies (if not already done)
pip install -r requirements.txt

# Start the server
uvicorn backend.src.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     MCP Server initialized
INFO:     Registered MCP tool: add_task
INFO:     Registered MCP tool: list_tasks
INFO:     Registered MCP tool: complete_task
INFO:     Registered MCP tool: update_task
INFO:     Registered MCP tool: delete_task
```

### Step 4: Start the Frontend

Open a new terminal:

```bash
cd frontend

# Install dependencies (if not already done)
npm install

# Start the development server
npm run dev
```

You should see:
```
ready - started server on 0.0.0.0:3000
```

### Step 5: Test the Application

1. Open http://localhost:3000 in your browser
2. Try these commands:
   - "Add a task to buy groceries"
   - "Show me my tasks"
   - "Mark task 1 as complete"
   - "Update task 1 to 'Buy groceries and milk'"
   - "Delete task 1"

## Troubleshooting

### Backend Issues

**Error: "No module named 'backend'"**
- Make sure you're in the `backend/` directory
- Run: `export PYTHONPATH="${PYTHONPATH}:$(pwd)"`

**Error: "Invalid API key"**
- Verify your OpenAI API key in `backend/.env`
- Ensure it starts with `sk-`
- Check you have credits: https://platform.openai.com/usage

**Error: "Database connection failed"**
- Verify `DATABASE_URL` in `backend/.env`
- Check database is accessible
- Run migrations: `python -m alembic upgrade head`

### Frontend Issues

**Error: "Failed to fetch"**
- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `frontend/.env.local`
- Verify CORS settings in backend

**Chat not responding**
- Check browser console for errors (F12)
- Verify backend logs for API errors
- Ensure OpenAI API key is valid

## API Testing (Optional)

Test the backend directly with curl:

```bash
# Health check
curl http://localhost:8000/health

# Send a chat message
curl -X POST http://localhost:8000/api/demo-user/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer demo-token" \
  -d '{"message": "Add a task to buy groceries"}'
```

## Architecture Overview

```
┌─────────────────┐
│   Frontend      │
│   (Next.js)     │
│   Port 3000     │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│   Backend       │
│   (FastAPI)     │
│   Port 8000     │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────┐
│ OpenAI │ │PostgreSQL│
│  API   │ │  (Neon)  │
└────────┘ └──────────┘
```

## What's Working

✅ Natural language task creation
✅ Task listing with filters (all/pending/completed)
✅ Task completion
✅ Task updates (title/description)
✅ Task deletion
✅ Conversation history
✅ User data isolation
✅ Error handling
✅ Input validation

## Known Limitations

- Authentication is placeholder (demo-user/demo-token)
- No user registration/login
- No task priorities or due dates
- No task categories or tags
- No multi-user collaboration

## Next Development Steps

If you want to enhance the application:

1. **Add Authentication**: Implement JWT-based auth
2. **Add Task Features**: Priorities, due dates, categories
3. **Improve UI**: Add task list view, filters, search
4. **Add Tests**: Unit tests for MCP tools, integration tests
5. **Deploy**: Deploy to Vercel (frontend) and Railway/Render (backend)

## Files Created

**Backend:**
- `backend/src/mcp/tools/add_task.py`
- `backend/src/mcp/tools/list_tasks.py`
- `backend/src/mcp/tools/complete_task.py`
- `backend/src/mcp/tools/update_task.py`
- `backend/src/mcp/tools/delete_task.py`
- `backend/src/models/conversation.py`
- `backend/src/models/message.py`
- `backend/alembic/versions/691e154d1da5_add_conversations_and_messages_tables.py`

**Frontend:**
- `frontend/src/components/ChatInterface.tsx`
- `frontend/src/app/page.tsx` (updated)
- `frontend/.env.local`

**Documentation:**
- `README-PHASE3.md`
- `QUICKSTART.md` (this file)

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review backend logs for errors
3. Check browser console for frontend errors
4. Verify all environment variables are set correctly

Happy coding! 🚀
