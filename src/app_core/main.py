"""
Main Application File for StockAI_Trader.

This file initializes the FastAPI application, includes the necessary API routers,
and defines application-wide event handlers like startup and shutdown.
"""

import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager

from src.app_core.config import settings
from src.app_core.logger import logger
# from src.database.db_session import init_db, close_db
# from src.chat_interface.api import router as chat_router  # Example router import
# from src.auth_system.api import router as auth_router    # Example router import


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    This context manager handles application startup and shutdown events.
    It is the recommended way to manage resources in modern FastAPI.
    """
    logger.info("Application starting up...")
    # Initialize database connections
    # await init_db()

    yield

    logger.info("Application shutting down...")
    # Close database connections
    # await close_db()


# Initialize the FastAPI application instance
app = FastAPI(
    title=settings.app.APP_NAME,
    version=settings.app.APP_VERSION,
    description=settings.app.APP_DESCRIPTION,
    debug=settings.app.DEBUG_MODE,
    lifespan=lifespan,
)


@app.get("/", tags=["Health Check"])
async def health_check():
    """
    Root endpoint for health checking.

    Provides a simple 200 OK response to indicate the service is up and running.
    Useful for load balancers and uptime monitoring.
    """
    logger.info("Health check endpoint was called.")
    return {"status": "ok", "message": f"Welcome to {settings.app.APP_NAME} v{settings.app.APP_VERSION}"}


# Include API routers from other modules
# app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
# app.include_router(chat_router, prefix="/chat", tags=["Chat Interface"])
# ... add other routers here


# A runnable block for local development and debugging.
# To run the app: `uvicorn src.app_core.main:app --reload`
if __name__ == "__main__":
    logger.info("Starting application in debug mode via __main__...")
    uvicorn.run(
        "src.app_core.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.app.LOG_LEVEL.lower()
    )
