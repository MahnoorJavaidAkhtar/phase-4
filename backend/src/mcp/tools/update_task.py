"""MCP tool for updating tasks."""
from sqlmodel import Session
from typing import Dict, Any, Optional
import logging
from datetime import datetime

from src.models.todo import Todo
from src.mcp.tools import ValidationError, NotFoundError, ForbiddenError, DatabaseError, validate_user_access

logger = logging.getLogger(__name__)


def update_task(
    session: Session,
    user_id: str,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update a task's title and/or description.

    Args:
        session: Database session
        user_id: User ID who owns the task (will be converted to int)
        task_id: ID of the task to update
        title: New task title (1-500 characters, optional)
        description: New task description (optional)

    Returns:
        Dictionary with task_id, status, title, and message

    Raises:
        ValidationError: If input validation fails
        NotFoundError: If task doesn't exist
        ForbiddenError: If user doesn't own the task
        DatabaseError: If database operation fails
    """
    # Validate at least one field is provided
    if title is None and description is None:
        raise ValidationError("At least one field (title or description) must be provided")

    # Validate title if provided
    if title is not None:
        if len(title.strip()) == 0:
            raise ValidationError("Task title cannot be empty")
        if len(title) > 500:
            raise ValidationError("Task title must be 500 characters or less")

    try:
        # Validate task exists and user has access
        todo = validate_user_access(session, task_id, user_id)

        # Update fields
        updated_fields = []
        if title is not None:
            todo.title = title.strip()
            updated_fields.append("title")
        if description is not None:
            todo.description = description.strip() if description else None
            updated_fields.append("description")

        todo.updated_at = datetime.utcnow()

        session.add(todo)
        session.commit()
        session.refresh(todo)

        logger.info(f"Updated todo {todo.id} for user {user_id}: {', '.join(updated_fields)}")

        # Return structured response
        return {
            "task_id": todo.id,
            "status": "success",
            "title": todo.title,
            "updated_fields": updated_fields,
            "message": f"Task '{todo.title}' has been updated successfully"
        }

    except (ValidationError, NotFoundError, ForbiddenError):
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Failed to update todo {task_id} for user {user_id}: {str(e)}", exc_info=True)
        raise DatabaseError(f"Failed to update task: {str(e)}")
