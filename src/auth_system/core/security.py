"""
Security Core Module.

This module provides core security functionalities, including password hashing,
password verification, and JSON Web Token (JWT) creation and decoding.
"""
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from src.app_core.config import settings
from src.app_core.logger import logger

# --- Password Hashing ---

# Initialize the CryptContext for password hashing.
# bcrypt is a strong, widely-used hashing algorithm.
# The "auto" scheme allows for upgrading hashing algorithms in the future.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain-text password against a hashed password.

    Args:
        plain_password: The password to verify.
        hashed_password: The stored, hashed password.

    Returns:
        True if the passwords match, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """

    Hashes a plain-text password.

    Args:
        password: The password to hash.

    Returns:
        The hashed password string.
    """
    return pwd_context.hash(password)


# --- JSON Web Tokens (JWT) ---

SECRET_KEY = settings.app.SECRET_KEY
ALGORITHM = settings.app.JWT_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.app.ACCESS_TOKEN_EXPIRE_MINUTES

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Creates a new JWT access token.

    Args:
        data: The data to encode in the token (e.g., user's username).
        expires_delta: The lifespan of the token. Defaults to the value in settings.

    Returns:
        The encoded JWT string.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    try:
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    except JWTError as e:
        logger.error(f"Error encoding JWT: {e}", exc_info=True)
        raise

def decode_access_token(token: str) -> Optional[dict]:
    """
    Decodes a JWT access token and validates its signature and expiration.

    Args:
        token: The JWT string to decode.

    Returns:
        The decoded payload as a dictionary if the token is valid, otherwise None.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        logger.warning(f"JWT decoding failed: {e}")
        return None
