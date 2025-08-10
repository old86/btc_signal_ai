"""
Database Session Management.

This module sets up the SQLAlchemy engine and session management for the
application. It provides a dependency (`get_db`) that can be used in
FastAPI endpoints to get a database session.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from src.app_core.config import settings
from src.app_core.logger import logger
from .models import Base

# Create an asynchronous engine instance.
# The pool_pre_ping setting helps prevent "database has gone away" errors.
try:
    engine = create_async_engine(
        settings.database.database_url,
        pool_pre_ping=True,
        echo=settings.app.DEBUG_MODE,  # Log SQL statements in debug mode
    )
    logger.info("Database engine created successfully.")
except Exception as e:
    logger.error(f"Failed to create database engine: {e}", exc_info=True)
    engine = None

# Create a session factory.
# AsyncSession is used for asynchronous operations.
AsyncSessionFactory = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def init_db():
    """
    Initializes the database and creates tables.
    This should be called during application startup.
    """
    if not engine:
        logger.error("Cannot initialize DB, engine is not available.")
        return

    async with engine.begin() as conn:
        logger.info("Creating database tables...")
        # The `metadata.create_all` method creates tables based on the
        # defined models. In a real production app, you would use a
        # migration tool like Alembic instead of this.
        # await conn.run_sync(Base.metadata.drop_all) # Use for testing
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created.")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency to get a database session.

    This is a generator that yields a new session for each request and
    ensures it is closed afterward, even if an error occurs.
    """
    if not AsyncSessionFactory:
        logger.error("Cannot get DB session, session factory is not available.")
        return

    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            logger.error(f"Database transaction failed: {e}", exc_info=True)
            await session.rollback()
            raise
        finally:
            await session.close()
