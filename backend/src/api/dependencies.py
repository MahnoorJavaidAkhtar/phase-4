"""API dependencies for dependency injection."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session
from src.database.connection import get_session
from src.services.auth_utils import decode_token
from typing import Optional


security = HTTPBearer()


def get_db_session() -> Session:
    """
    Get database session dependency.

    Yields:
        Database session
    """
    return Depends(get_session)


def validate_user_auth(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """
    Validate user authentication and extract user_id from JWT token.

    Args:
        credentials: HTTP Bearer token from Authorization header

    Returns:
        User ID as string

    Raises:
        HTTPException: If authentication fails or token is invalid
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Decode JWT token
    token = credentials.credentials
    payload = decode_token(token)

    if payload is None:
        raise credentials_exception

    # Extract user_id from token
    user_id: Optional[str] = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    return user_id
