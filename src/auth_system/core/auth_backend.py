"""
Authentication Backend and Dependencies.

This module provides the logic for user authentication and dependencies for
use in FastAPI endpoints to enforce authentication and retrieve the current user.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.app_core.logger import logger
from src.database.db_session import get_db
from src.database import models, schemas
from . import security
# A user service/repository would be a cleaner way to handle DB operations
# from src.services import user_service

# --- OAuth2 Setup ---

# This tells FastAPI which URL to use to get the token.
# The client will send a POST request with "username" and "password" to this URL.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

# --- Authentication Logic ---

async def authenticate_user(
    db: AsyncSession, username: str, password: str
) -> Optional[models.User]:
    """
    Authenticates a user by checking their username and password.

    Args:
        db: The database session.
        username: The user's username.
        password: The user's plain-text password.

    Returns:
        The authenticated User ORM model if credentials are valid, otherwise None.
    """
    # In a real app, this would be a call to a user service/repository.
    # user = await user_service.get_user_by_username(db, username=username)
    # Mock implementation for skeleton:
    from sqlalchemy.future import select
    result = await db.execute(select(models.User).filter(models.User.username == username))
    user = result.scalar_one_or_none()

    if not user:
        logger.warning(f"Authentication failed: User '{username}' not found.")
        return None

    if not security.verify_password(password, user.hashed_password):
        logger.warning(f"Authentication failed: Invalid password for user '{username}'.")
        return None

    return user

# --- FastAPI Dependencies ---

async def get_current_user(
    token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)
) -> models.User:
    """
    FastAPI dependency to get the current authenticated user.

    This function is used in `Depends()` to protect endpoints. It validates the
    JWT token from the request and returns the corresponding user from the database.

    Raises:
        HTTPException: If the token is invalid or the user doesn't exist.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = security.decode_access_token(token)
    if payload is None:
        raise credentials_exception

    username: Optional[str] = payload.get("sub")
    if username is None:
        raise credentials_exception

    # In a real app, this would be a call to a user service/repository.
    # user = await user_service.get_user_by_username(db, username=username)
    # Mock implementation for skeleton:
    from sqlalchemy.future import select
    result = await db.execute(select(models.User).filter(models.User.username == username))
    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    return user

async def get_current_active_user(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    """
    FastAPI dependency that builds on `get_current_user` to also check
    if the user is active.
    """
    if not current_user.is_active:
        logger.warning(f"Authentication attempt by inactive user: {current_user.username}")
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def get_current_superuser(
    current_user: models.User = Depends(get_current_active_user)
) -> models.User:
    """
    FastAPI dependency to ensure the current user is a superuser.
    """
    if not current_user.is_superuser:
        logger.warning(f"Superuser access denied for user: {current_user.username}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The user doesn't have enough privileges"
        )
    return current_user
