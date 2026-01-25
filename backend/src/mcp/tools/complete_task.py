"""MCP tool for completing tasks."""
from sqlmodel import Session
from typing import Dict, Any
import logging
from datetime import datetime

from src.models.todo import Todo
from src.mcp.tools import ValidationError, NotFoundError, ForbiddenError, DatabaseError, validate_user_access

logger = logging.getLogger(__name__)


def complete_task(
    session: Session,
    user_id: str,
    task_id: int
) -> Dict[str, Any]:
    """
    Mark a task as complete.

    Args:
        session: Database session
        user_id: User ID who owns the task (will be converted to int)
        task_id: ID of the task to complete

    Returns:
        Dictionary with task_id, status, title, and message

    Raises:
        NotFoundError: If task doesn't exist
        ForbiddenError: If user doesn't own the task
        DatabaseError: If database operation fails
    """
    try:
        # Validate task exists and user has access
        todo = validate_user_access(session, task_id, user_id)

        # Check if already completed
        if todo.is_complete:
            return {
                "task_id": todo.id,
                "status": "already_completed",
                "title": todo.title,
                "message": f"Task '{todo.title}' was already marked as complete"
            }

        # Mark as completed
        todo.is_complete = True
        todo.updated_at = datetime.utcnow()

        session.add(todo)
        session.commit()
        session.refresh(todo)

        logger.info(f"Completed todo {todo.id} for user {user_id}: {todo.title}")

        # Return structured response
        return {
            "task_id": todo.id,
            "status": "success",
            "title": todo.title,
            "message": f"Task '{todo.title}' has been marked as complete"
        }

    except (NotFoundError, ForbiddenError):
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Failed to complete todo {task_id} for user {user_id}: {str(e)}", exc_info=True)
        raise DatabaseError(f"Failed to complete task: {str(e)}")
