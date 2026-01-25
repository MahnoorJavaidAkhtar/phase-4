"""MCP tool for adding tasks."""
from sqlmodel import Session
from typing import Dict, Any
import logging

from src.models.todo import Todo
from src.mcp.tools import ValidationError, DatabaseError

logger = logging.getLogger(__name__)


def add_task(
    session: Session,
    user_id: str,
    title: str,
    description: str = ""
) -> Dict[str, Any]:
    """
    Add a new task for the user.

    Args:
        session: Database session
        user_id: User ID who owns the task (will be converted to int)
        title: Task title (1-500 characters)
        description: Optional task description

    Returns:
        Dictionary with task_id, status, title, and message

    Raises:
        ValidationError: If input validation fails
        DatabaseError: If database operation fails
    """
    # Input validation for title
    if not title or len(title.strip()) == 0:
        raise ValidationError("Task title cannot be empty")

    if len(title) > 500:
        raise ValidationError("Task title must be 500 characters or less")

    # Convert user_id to int
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        raise ValidationError("Invalid user ID format")

    try:
        # Create new todo
        todo = Todo(
            user_id=user_id_int,
            title=title.strip(),
            description=description.strip() if description else None,
            is_complete=False
        )

        # Save to database
        session.add(todo)
        session.commit()
        session.refresh(todo)

        logger.info(f"Created todo {todo.id} for user {user_id}: {title}")

        # Return structured response
        return {
            "task_id": todo.id,
            "status": "success",
            "title": todo.title,
            "message": f"Task '{todo.title}' has been created successfully"
        }

    except Exception as e:
        session.rollback()
        logger.error(f"Failed to create todo for user {user_id}: {str(e)}", exc_info=True)
        raise DatabaseError(f"Failed to create task: {str(e)}")
