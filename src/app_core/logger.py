"""
Unified Logging Module for StockAI_Trader.

This module sets up a standardized logger using the Loguru library.
It can be configured to log to the console and/or to a file with rotation.
The configuration (e.g., log level) is sourced from the central settings module.

To use in any other module:
`from src.app_core.logger import logger`
"""

import sys
from loguru import logger
from .config import settings

# A sink function for filtering logs, if needed in the future.
# def is_production(record):
#     return settings.app.DEBUG_MODE is False

# Remove the default handler to ensure a single, consistent configuration.
logger.remove()

# Configure the console logger.
# This logger is optimized for development with colorized output.
logger.add(
    sys.stderr,
    level=settings.app.LOG_LEVEL.upper(),
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
           "<level>{level: <8}</level> | "
           "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
           "<level>{message}</level>",
    colorize=True,
    backtrace=settings.app.DEBUG_MODE,  # Show full stack trace in debug mode
    diagnose=settings.app.DEBUG_MODE,   # Add exception variables for easier debugging
)

# Configure the file logger for production and audit trails.
# This logger writes to a file and rotates it based on size or time.
# It is disabled by default and should be enabled in production environments.
if not settings.app.DEBUG_MODE:
    log_file_path = f"{settings.app.APP_NAME.lower()}.log"
    logger.add(
        log_file_path,
        level=settings.app.LOG_LEVEL.upper(),
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="10 MB",      # Rotates the file when it reaches 10 MB.
        retention="30 days",   # Keeps log files for up to 30 days.
        compression="zip",     # Compresses old log files.
        encoding="utf-8",
        backtrace=False,       # Avoid verbose backtraces in production logs.
        diagnose=False,
    )

logger.info("Logger initialized successfully.")
logger.debug(f"Application settings loaded: {settings.app.model_dump_json(indent=2)}")
