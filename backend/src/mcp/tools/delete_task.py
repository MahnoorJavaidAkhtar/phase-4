"""MCP tool for deleting tasks."""
from sqlmodel import Session
from typing import Dict, Any
import logging

from src.models.todo import Todo
from src.mcp.tools import NotFoundError, ForbiddenError, DatabaseError, validate_user_access

logger = logging.getLogger(__name__)


def delete_task(
    session: Session,
    user_id: str,
    task_id: int
) -> Dict[str, Any]:
    """
    Delete a task permanently.

    Args:
        session: Database session
        user_id: User ID who owns the task (will be converted to int)
        task_id: ID of the task to delete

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

        # Store title for response message
        todo_title = todo.title

        # Delete todo
        session.delete(todo)
        session.commit()

        logger.info(f"Deleted todo {task_id} for user {user_id}: {todo_title}")

        # Return structured response
        return {
            "task_id": task_id,
            "status": "success",
            "title": todo_title,
            "message": f"Task '{todo_title}' has been deleted successfully"
        }

    except (NotFoundError, ForbiddenError):
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Failed to delete todo {task_id} for user {user_id}: {str(e)}", exc_info=True)
        raise DatabaseError(f"Failed to delete task: {str(e)}")
