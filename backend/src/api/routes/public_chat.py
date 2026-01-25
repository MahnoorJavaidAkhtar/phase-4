"""Public chat API routes (no authentication required)."""
from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging

from src.agents.chat_agent import create_chat_agent, execute_agent
from src.mcp.server import mcp_server

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory session storage for unauthenticated users
# Format: {session_id: {"messages": [...], "expires_at": datetime}}
session_store: Dict[str, Dict[str, Any]] = {}


def cleanup_expired_sessions():
    """Remove expired sessions from memory."""
    now = datetime.utcnow()
    expired_sessions = [
        session_id for session_id, data in session_store.items()
        if data["expires_at"] < now
    ]
    for session_id in expired_sessions:
        del session_store[session_id]


def get_session_messages(session_id: str) -> List[Dict[str, str]]:
    """Get conversation history for a session."""
    cleanup_expired_sessions()
    session_data = session_store.get(session_id)
    if session_data and session_data["expires_at"] > datetime.utcnow():
        return session_data["messages"]
    return []


def save_session_message(session_id: str, role: str, content: str):
    """Save a message to session storage."""
    cleanup_expired_sessions()
    if session_id not in session_store:
        session_store[session_id] = {
            "messages": [],
            "expires_at": datetime.utcnow() + timedelta(hours=1)
        }
    session_store[session_id]["messages"].append({
        "role": role,
        "content": content
    })
    # Update expiration time
    session_store[session_id]["expires_at"] = datetime.utcnow() + timedelta(hours=1)


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str = Field(..., min_length=1, max_length=10000, description="User message")


class ChatResponse(BaseModel):
    """Chat response model."""
    conversation_id: int
    response: str
    tool_calls: List[Dict[str, Any]] = []


@router.post("/chat", response_model=ChatResponse)
async def public_chat(
    request: Request,
    chat_request: ChatRequest,
    x_session_id: str = Header(..., alias="X-Session-ID")
):
    """
    Public chat endpoint for unauthenticated users.

    Uses session_id for temporary conversation tracking.
    Conversations are stored in memory with 1-hour TTL and are NOT persisted to database.

    Args:
        request: FastAPI request object
        chat_request: Chat request with message
        x_session_id: Session ID from header for tracking conversation

    Returns:
        Chat response with session-based conversation_id and assistant response
    """
    try:
        # Get conversation history from session storage
        conversation_history = get_session_messages(x_session_id)

        # Save user message to session
        save_session_message(x_session_id, "user", chat_request.message)

        # Execute agent with conversation history
        agent = create_chat_agent(mcp_server.get_tools())
        agent_response = execute_agent(
            agent,
            conversation_history + [{"role": "user", "content": chat_request.message}],
            x_session_id  # Use session_id as user_id for public chats
        )

        # Save assistant response to session
        assistant_response = agent_response.get("response", "I'm sorry, I couldn't process that.")
        save_session_message(x_session_id, "assistant", assistant_response)

        # Return response with session_id as conversation_id (hash to int for compatibility)
        return ChatResponse(
            conversation_id=hash(x_session_id) % (10 ** 8),  # Convert to int for response model
            response=assistant_response,
            tool_calls=agent_response.get("tool_calls", [])
        )

    except Exception as e:
        logger.error(f"Error processing public chat request: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
