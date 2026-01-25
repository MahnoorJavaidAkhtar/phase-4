"""MCP tool for listing tasks."""
from sqlmodel import Session, select
from typing import Dict, Any, List, Optional
import logging

from src.models.todo import Todo
from src.mcp.tools import ValidationError, DatabaseError

logger = logging.getLogger(__name__)


def list_tasks(
    session: Session,
    user_id: str,
    status: str = "all"
) -> Dict[str, Any]:
    """
    List tasks for the user with optional status filtering.

    Args:
        session: Database session
        user_id: User ID who owns the tasks (will be converted to int)
        status: Filter by status - "all", "pending", or "completed"

    Returns:
        Dictionary with tasks array, count, and status

    Raises:
        ValidationError: If status parameter is invalid
        DatabaseError: If database operation fails
    """
    # Validate status parameter
    valid_statuses = ["all", "pending", "completed"]
    if status not in valid_statuses:
        raise ValidationError(
            f"Invalid status '{status}'. Must be one of: {', '.join(valid_statuses)}"
        )

    # Convert user_id to int
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        raise ValidationError("Invalid user ID format")

    try:
        # Build query based on status filter
        query = select(Todo).where(Todo.user_id == user_id_int)

        if status == "pending":
            query = query.where(Todo.is_complete == False)
        elif status == "completed":
            query = query.where(Todo.is_complete == True)
        # "all" doesn't add any filter

        # Order by created_at descending (newest first)
        query = query.order_by(Todo.created_at.desc())

        # Execute query
        todos = session.exec(query).all()

        # Convert todos to dictionaries
        task_list = [
            {
                "id": todo.id,
                "title": todo.title,
                "description": todo.description,
                "completed": todo.is_complete,
                "created_at": todo.created_at.isoformat(),
                "updated_at": todo.updated_at.isoformat()
            }
            for todo in todos
        ]

        logger.info(f"Listed {len(task_list)} todos for user {user_id} with status={status}")

        # Handle empty task list
        if len(task_list) == 0:
            message = {
                "all": "You don't have any tasks yet. Add one to get started!",
                "pending": "You don't have any pending tasks. Great job!",
                "completed": "You haven't completed any tasks yet."
            }[status]
        else:
            message = f"Found {len(task_list)} {status} task(s)"

        # Return structured response
        return {
            "tasks": task_list,
            "count": len(task_list),
            "status": status,
            "message": message
        }

    except ValidationError:
        raise
    except Exception as e:
        logger.error(f"Failed to list todos for user {user_id}: {str(e)}", exc_info=True)
        raise DatabaseError(f"Failed to list tasks: {str(e)}")
