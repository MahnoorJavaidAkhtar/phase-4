"""Chat API routes."""
from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlmodel import Session, select
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging

from src.database.connection import get_session
from src.api.dependencies import validate_user_auth
from src.models.conversation import Conversation
from src.models.message import Message, MessageRole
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
    conversation_id: Optional[int] = Field(None, description="Existing conversation ID")
    message: str = Field(..., min_length=1, max_length=10000, description="User message")


class ChatResponse(BaseModel):
    """Chat response model."""
    conversation_id: int
    response: str
    tool_calls: List[Dict[str, Any]] = []


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat(
    request: Request,
    user_id: str,
    chat_request: ChatRequest,
    session: Session = Depends(get_session),
    auth_user: str = Depends(validate_user_auth)
):
    """
    Chat endpoint for natural language task management.
    Rate limited to 20 requests per minute per user.

    Args:
        request: FastAPI request object
        user_id: User ID from path
        chat_request: Chat request with message and optional conversation_id
        session: Database session
        auth_user: Authenticated user ID

    Returns:
        Chat response with conversation_id and assistant response
    """
    # Validate user_id matches authenticated user
    if user_id != auth_user:
        raise HTTPException(status_code=403, detail="Access denied")

    try:
        # Get or create conversation
        if chat_request.conversation_id:
            # Load existing conversation
            conversation = session.get(Conversation, chat_request.conversation_id)
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
            if conversation.user_id != user_id:
                raise HTTPException(status_code=403, detail="Access denied to conversation")

            # Load conversation history (last 50 messages)
            messages_query = select(Message).where(
                Message.conversation_id == chat_request.conversation_id
            ).order_by(Message.created_at.asc()).limit(50)
            messages = session.exec(messages_query).all()
            conversation_history = [
                {"role": msg.role.value, "content": msg.content}
                for msg in messages
            ]
        else:
            # Create new conversation
            conversation = Conversation(user_id=user_id)
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
            conversation_history = []

        # Save user message
        user_message = Message(
            conversation_id=conversation.id,
            user_id=user_id,
            role=MessageRole.USER,
            content=chat_request.message
        )
        session.add(user_message)

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        session.add(conversation)
        session.commit()

        # Execute agent with conversation history
        agent = create_chat_agent(mcp_server.get_tools())
        agent_response = execute_agent(
            agent,
            conversation_history + [{"role": "user", "content": chat_request.message}],
            user_id
        )

        # Save assistant response
        assistant_message = Message(
            conversation_id=conversation.id,
            user_id=user_id,
            role=MessageRole.ASSISTANT,
            content=agent_response.get("response", "I'm sorry, I couldn't process that.")
        )
        session.add(assistant_message)
        session.commit()

        return ChatResponse(
            conversation_id=conversation.id,
            response=agent_response.get("response", ""),
            tool_calls=agent_response.get("tool_calls", [])
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error processing chat request", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

