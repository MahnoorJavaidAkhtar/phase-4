# Quickstart Guide: Todo AI Chatbot

**Feature**: 003-todo-ai-chatbot | **Date**: 2026-01-24

## Overview

This guide provides setup and development instructions for the Todo AI Chatbot feature. Follow these steps to get the development environment running locally.

---

## Prerequisites

### Required Software
- **Python**: 3.11 or higher
- **Node.js**: 18.x or higher
- **npm** or **yarn**: Latest version
- **PostgreSQL**: 14 or higher (or Neon account for serverless)
- **Git**: For version control

### Required Accounts
- **OpenAI Account**: For Agents SDK and ChatKit
  - API key with access to GPT-4
  - Domain key for ChatKit (after frontend deployment)
- **Neon Account** (recommended): For serverless PostgreSQL
  - Or local PostgreSQL installation

---

## Project Structure

```
phase-1-and-2/
├── backend/                 # FastAPI backend with MCP server
│   ├── src/
│   │   ├── models/         # Database models
│   │   ├── mcp/            # MCP server and tools
│   │   ├── agents/         # OpenAI Agents SDK integration
│   │   ├── api/            # REST API endpoints
│   │   └── database/       # Database configuration
│   ├── tests/              # Backend tests (optional)
│   ├── requirements.txt    # Python dependencies
│   └── .env                # Environment variables
├── frontend/               # Next.js frontend with ChatKit
│   ├── src/
│   │   ├── app/           # Next.js pages
│   │   ├── components/    # React components
│   │   └── services/      # API client
│   ├── package.json       # Node dependencies
│   └── .env.local         # Frontend environment variables
└── specs/                 # Feature specifications
    └── 003-todo-ai-chatbot/
```

---

## Backend Setup

### 1. Create Backend Directory Structure

```bash
mkdir -p backend/src/{models,mcp/tools,agents,api/routes,database/migrations}
mkdir -p backend/tests
cd backend
```

### 2. Create Python Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Python Dependencies

Create `requirements.txt`:

```txt
# Web Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
python-multipart==0.0.6

# Database
sqlmodel==0.0.14
psycopg2-binary==2.9.9
alembic==1.13.1

# OpenAI & MCP
openai==1.10.0
mcp-sdk==0.1.0  # Official MCP SDK version

# Utilities
pydantic==2.5.3
pydantic-settings==2.1.0
python-dotenv==1.0.0

# Development
pytest==7.4.4
pytest-asyncio==0.23.3
httpx==0.26.0
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create `.env` file in `backend/`:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/todo_chatbot
# Or for Neon:
# DATABASE_URL=postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/todo_chatbot?sslmode=require

# OpenAI
OPENAI_API_KEY=sk-...

# Application
APP_ENV=development
LOG_LEVEL=INFO

# CORS (for local development)
CORS_ORIGINS=http://localhost:3000
```

### 5. Initialize Database

```bash
# Create database (if using local PostgreSQL)
createdb todo_chatbot

# Run migrations (after creating migration files)
alembic upgrade head
```

### 6. Run Backend Server

```bash
# From backend directory
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

---

## Frontend Setup

### 1. Create Frontend Directory Structure

```bash
mkdir -p frontend/src/{app,components,services,types}
cd frontend
```

### 2. Initialize Next.js Project

```bash
# Create Next.js app with TypeScript
npx create-next-app@latest . --typescript --tailwind --app --no-src-dir

# Or manually install dependencies
npm init -y
npm install next@14 react@18 react-dom@18
npm install -D typescript @types/react @types/node
npm install -D tailwindcss postcss autoprefixer
npm install -D eslint eslint-config-next
```

### 3. Install Additional Dependencies

```bash
# OpenAI ChatKit
npm install @openai/chatkit

# HTTP client
npm install axios

# Development tools
npm install -D prettier
```

### 4. Configure Environment Variables

Create `.env.local` file in `frontend/`:

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000

# OpenAI ChatKit (add after deployment)
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key-here

# Authentication (if applicable)
NEXT_PUBLIC_AUTH_URL=http://localhost:8000/auth
```

### 5. Run Frontend Development Server

```bash
# From frontend directory
npm run dev
```

Frontend will be available at: `http://localhost:3000`

---

## Database Setup

### Option 1: Local PostgreSQL

```bash
# Install PostgreSQL (if not already installed)
# On macOS:
brew install postgresql@14
brew services start postgresql@14

# On Ubuntu:
sudo apt-get install postgresql-14
sudo systemctl start postgresql

# Create database and user
psql postgres
CREATE DATABASE todo_chatbot;
CREATE USER todo_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE todo_chatbot TO todo_user;
\q
```

### Option 2: Neon Serverless PostgreSQL (Recommended)

1. Sign up at https://neon.tech
2. Create a new project
3. Copy the connection string
4. Update `DATABASE_URL` in backend `.env`

---

## Database Migrations

### Initialize Alembic

```bash
# From backend directory
alembic init alembic

# Edit alembic.ini to use environment variable
# sqlalchemy.url = driver://user:pass@localhost/dbname
# Change to:
# sqlalchemy.url =
```

Edit `alembic/env.py`:

```python
from src.models import Task, Conversation, Message
from src.database.connection import get_database_url

config.set_main_option("sqlalchemy.url", get_database_url())
target_metadata = SQLModel.metadata
```

### Create Initial Migration

```bash
# Generate migration from models
alembic revision --autogenerate -m "Initial schema with conversations and messages"

# Review the generated migration in alembic/versions/

# Apply migration
alembic upgrade head
```

---

## Development Workflow

### 1. Start Backend

```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn src.main:app --reload --port 8000
```

### 2. Start Frontend

```bash
cd frontend
npm run dev
```

### 3. Access Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 4. Test Chat Endpoint

```bash
# Using curl
curl -X POST http://localhost:8000/api/user123/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d '{"message": "Add a task to buy groceries"}'

# Using httpie
http POST localhost:8000/api/user123/chat \
  message="Add a task to buy groceries" \
  Authorization:"Bearer test-token"
```

---

## OpenAI ChatKit Configuration

### 1. Deploy Frontend (Required for Domain Allowlist)

Deploy to Vercel, Netlify, or your preferred hosting:

```bash
# Example: Vercel deployment
npm install -g vercel
vercel deploy
```

### 2. Configure Domain Allowlist

1. Go to https://platform.openai.com/settings/organization/security/domain-allowlist
2. Click "Add domain"
3. Enter your deployed frontend URL (e.g., `https://your-app.vercel.app`)
4. Save and copy the domain key

### 3. Update Environment Variables

Add the domain key to `.env.local`:

```env
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key-here
```

### 4. Redeploy Frontend

```bash
vercel deploy --prod
```

---

## Testing

### Backend Tests (Optional)

```bash
# From backend directory
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Frontend Tests (Optional)

```bash
# From frontend directory
npm test

# With coverage
npm test -- --coverage
```

### Manual Testing Checklist

- [ ] Create new conversation
- [ ] Add task through chat
- [ ] List tasks through chat
- [ ] Complete task through chat
- [ ] Update task through chat
- [ ] Delete task through chat
- [ ] Resume existing conversation
- [ ] Handle ambiguous requests
- [ ] Handle errors gracefully

---

## Troubleshooting

### Backend Issues

**Issue**: Database connection fails
```bash
# Check PostgreSQL is running
pg_isready

# Check connection string
echo $DATABASE_URL

# Test connection
psql $DATABASE_URL
```

**Issue**: OpenAI API errors
```bash
# Verify API key
echo $OPENAI_API_KEY

# Check API key validity
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

**Issue**: Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.11+
```

### Frontend Issues

**Issue**: ChatKit not loading
- Verify domain allowlist configuration
- Check NEXT_PUBLIC_OPENAI_DOMAIN_KEY is set
- Check browser console for errors

**Issue**: API connection fails
- Verify backend is running on port 8000
- Check NEXT_PUBLIC_API_URL is correct
- Check CORS configuration in backend

**Issue**: Build errors
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Check Node version
node --version  # Should be 18+
```

---

## Environment-Specific Configuration

### Development

```env
# Backend .env
APP_ENV=development
LOG_LEVEL=DEBUG
CORS_ORIGINS=http://localhost:3000

# Frontend .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Production

```env
# Backend .env
APP_ENV=production
LOG_LEVEL=INFO
CORS_ORIGINS=https://your-app.vercel.app

# Frontend .env.local
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-production-domain-key
```

---

## Next Steps

After completing setup:

1. **Review Specifications**: Read `spec.md`, `plan.md`, and `research.md`
2. **Review Contracts**: Study `contracts/mcp-tools.yaml` and `contracts/api-endpoints.yaml`
3. **Review Data Model**: Understand `data-model.md`
4. **Generate Tasks**: Run `/sp.tasks` to generate implementation tasks
5. **Start Implementation**: Run `/sp.implement` to begin development

---

## Useful Commands

```bash
# Backend
cd backend
source venv/bin/activate
uvicorn src.main:app --reload
alembic upgrade head
pytest tests/ -v

# Frontend
cd frontend
npm run dev
npm run build
npm run lint

# Database
psql $DATABASE_URL
alembic revision --autogenerate -m "description"
alembic upgrade head
alembic downgrade -1

# Git
git status
git add .
git commit -m "message"
git push
```

---

## Support Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **OpenAI Agents SDK**: https://platform.openai.com/docs/agents
- **MCP SDK Documentation**: https://modelcontextprotocol.io/docs
- **OpenAI ChatKit**: https://platform.openai.com/docs/chatkit
- **Next.js Documentation**: https://nextjs.org/docs
- **SQLModel Documentation**: https://sqlmodel.tiangolo.com
- **Neon Documentation**: https://neon.tech/docs

---

**Status**: ✅ Quickstart guide complete and ready for development
