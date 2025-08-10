"""
Pydantic Schemas for Data Validation and Serialization.

This module defines the Pydantic models that are used by the FastAPI API
for request and response validation, and for serializing data.

These schemas are separate from the SQLAlchemy ORM models to provide a clear
decoupling between the database layer and the API layer.
"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr
from enum import Enum

# --- Enums (can be shared with models or defined here) ---
class TradeType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class TradeStatus(str, Enum):
    PENDING = "PENDING"
    EXECUTED = "EXECUTED"
    FAILED = "FAILED"


# --- Base Schemas ---
# These are common fields that can be inherited.

class TunedModel(BaseModel):
    """A base model that configures Pydantic to work well with ORM models."""
    class Config:
        from_attributes = True # Replaces orm_mode in Pydantic v2


# --- Trade Schemas ---

class TradeBase(TunedModel):
    """Base schema for a trade."""
    symbol: str = Field(..., max_length=10, description="Stock symbol (e.g., AAPL)")
    quantity: Decimal = Field(..., gt=0, description="Quantity of the trade")
    trade_type: TradeType

class TradeCreate(TradeBase):
    """Schema for creating a new trade via the API."""
    # Price might be optional if it's a market order
    price: Optional[Decimal] = Field(None, gt=0, description="Execution price (if limit order)")

class Trade(TradeBase):
    """Schema for representing a trade in API responses."""
    id: int
    user_id: int
    status: TradeStatus
    price: Decimal # Price is no longer optional once the trade is created
    timestamp: datetime


# --- User Schemas ---

class UserBase(TunedModel):
    """Base schema for a user."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str = Field(..., min_length=8, description="User's password")

class UserUpdate(TunedModel):
    """Schema for updating a user's profile."""
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

class User(UserBase):
    """Schema for representing a user in API responses (without password)."""
    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime
    # Include related data in the response
    trades: List[Trade] = []


# --- Token Schemas (for authentication) ---

class Token(TunedModel):
    """Schema for the access token response."""
    access_token: str
    token_type: str

class TokenData(TunedModel):
    """Schema for the data encoded within a JWT."""
    username: Optional[str] = None
