"""
Database ORM Models using SQLAlchemy.

This module defines the database table structures as Python classes using
SQLAlchemy's Declarative Mapping. Each class corresponds to a table in the
database.
"""
from datetime import datetime
from decimal import Decimal
from typing import List
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Enum,
    Numeric,
    Boolean,
)
from sqlalchemy.orm import declarative_base, relationship, Mapped

# Base class for all ORM models
Base = declarative_base()


class User(Base):
    """ORM model for the 'users' table."""
    __tablename__ = "users"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    username: Mapped[str] = Column(String, unique=True, index=True, nullable=False)
    email: Mapped[str] = Column(String, unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = Column(String, nullable=False)
    is_active: Mapped[bool] = Column(Boolean, default=True)
    is_superuser: Mapped[bool] = Column(Boolean, default=False)
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)

    # Relationships
    trades: Mapped[List["Trade"]] = relationship("Trade", back_populates="user")
    # A user profile could be a one-to-one relationship
    # profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="user")


class Trade(Base):
    """ORM model for the 'trades' table."""
    __tablename__ = "trades"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = Column(Integer, ForeignKey("users.id"), nullable=False)
    symbol: Mapped[str] = Column(String(10), index=True, nullable=False)
    quantity: Mapped[Decimal] = Column(Numeric(18, 8), nullable=False)
    price: Mapped[Decimal] = Column(Numeric(18, 8), nullable=False)
    trade_type: Mapped[str] = Column(Enum("BUY", "SELL", name="trade_type_enum"), nullable=False)
    status: Mapped[str] = Column(Enum("PENDING", "EXECUTED", "FAILED", name="trade_status_enum"), default="PENDING")
    timestamp: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)

    # Relationship to User
    user: Mapped["User"] = relationship("User", back_populates="trades")


class StockData(Base):
    """ORM model for storing historical stock data."""
    __tablename__ = "stock_data"

    id: Mapped[int] = Column(Integer, primary_key=True)
    symbol: Mapped[str] = Column(String(10), index=True, nullable=False)
    date: Mapped[datetime] = Column(DateTime, index=True, nullable=False)
    open: Mapped[Decimal] = Column(Numeric(18, 8))
    high: Mapped[Decimal] = Column(Numeric(18, 8))
    low: Mapped[Decimal] = Column(Numeric(18, 8))
    close: Mapped[Decimal] = Column(Numeric(18, 8))
    volume: Mapped[int] = Column(Integer)

    __table_args__ = (
        # Unique constraint on symbol and date to prevent duplicate entries
        # This is crucial for data integrity
        # UniqueConstraint('symbol', 'date', name='uq_symbol_date'),
    )


# You can add other models here, e.g., for portfolios, positions,
# strategy configurations, logs, etc.
#
# class Position(Base):
#     __tablename__ = "positions"
#     ...
