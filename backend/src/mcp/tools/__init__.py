"""MCP tool utilities and base structures."""
from typing import Dict, Any
from sqlmodel import Session
from src.models.todo import Todo
from src.models.conversation import Conversation


class NotFoundError(Exception):
    """Raised when a resource is not found."""
    pass


class ForbiddenError(Exception):
    """Raised when access is denied."""
    pass


class ValidationError(Exception):
    """Raised when input validation fails."""
    pass


class DatabaseError(Exception):
    """Raised when database operation fails."""
    pass


def validate_user_access(session: Session, task_id: int, user_id: str) -> Todo:
    """
    Validate that the user owns the task.

    Args:
        session: Database session
        task_id: Task ID to validate
        user_id: User ID to check ownership (will be converted to int)

    Returns:
        Todo object if validation passes

    Raises:
        NotFoundError: If task doesn't exist
        ForbiddenError: If user doesn't own the task
        ValidationError: If user_id format is invalid
    """
    # Convert user_id to int
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        raise ValidationError("Invalid user ID format")

    todo = session.get(Todo, task_id)
    if not todo:
        raise NotFoundError(f"Task {task_id} not found")
    if todo.user_id != user_id_int:
        raise ForbiddenError("Access denied")
    return todo


def validate_conversation_access(session: Session, conversation_id: int, user_id: str) -> Conversation:
    """
    Validate that the user owns the conversation.

    Args:
        session: Database session
        conversation_id: Conversation ID to validate
        user_id: User ID to check ownership

    Returns:
        Conversation object if validation passes

    Raises:
        NotFoundError: If conversation doesn't exist
        ForbiddenError: If user doesn't own the conversation
    """
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise NotFoundError(f"Conversation {conversation_id} not found")
    if conversation.user_id != user_id:
        raise ForbiddenError("Access denied")
    return conversation


def handle_tool_error(error: Exception, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert exceptions to structured error responses.

    Args:
        error: The exception that occurred
        tool_name: Name of the tool that failed
        params: Parameters passed to the tool

    Returns:
        Structured error response dictionary
    """
    if isinstance(error, NotFoundError):
        return {
            "error": str(error),
            "error_code": "NOT_FOUND",
            "details": params
        }
    elif isinstance(error, ValidationError):
        return {
            "error": str(error),
            "error_code": "VALIDATION_ERROR"
        }
    elif isinstance(error, ForbiddenError):
        return {
            "error": str(error),
            "error_code": "FORBIDDEN"
        }
    else:
        # Log unexpected errors
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Unexpected error in {tool_name}", exc_info=True, extra={
            "tool": tool_name,
            "params": params
        })
        return {
            "error": "An unexpected error occurred",
            "error_code": "INTERNAL_ERROR"
        }
