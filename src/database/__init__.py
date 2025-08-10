"""
Database Package.

This package contains all modules related to the database, including
ORM models, Pydantic schemas for data validation, and session management.
"""
# This file makes the 'database' directory a Python package.

# Expose key components for easier access from other parts of the app.
from .db_session import get_db, init_db
from .models import Base, User, Trade
from .schemas import UserCreate, TradeCreate
