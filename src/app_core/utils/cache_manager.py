"""
Cache Management Module.

This module provides a centralized interface for interacting with a cache backend,
such as Redis. It abstracts the specific client library, allowing the rest of
the application to use simple `get`, `set`, and `delete` functions.

This promotes the "pluggable" architecture principle, where the cache
backend can be changed with minimal code modification elsewhere.
"""
from typing import Any, Optional
import redis.asyncio as redis
from redis.asyncio.connection import ConnectionPool

from src.app_core.config import settings
from src.app_core.logger import logger

# Global variable for the connection pool
_redis_pool: Optional[ConnectionPool] = None

async def init_cache_pool():
    """
    Initializes the Redis connection pool.
    This should be called once on application startup.
    """
    global _redis_pool
    if _redis_pool is None:
        try:
            # Construct Redis URL from settings, assuming a similar structure
            # to the database settings.
            redis_url = f"redis://{settings.database.DB_HOST}:6379"
            _redis_pool = ConnectionPool.from_url(redis_url, max_connections=10, decode_responses=True)
            logger.info(f"Redis connection pool initialized successfully for URL: {redis_url}")
        except Exception as e:
            logger.error(f"Failed to initialize Redis connection pool: {e}", exc_info=True)
            _redis_pool = None

async def close_cache_pool():
    """
    Closes the Redis connection pool.
    This should be called once on application shutdown.
    """
    global _redis_pool
    if _redis_pool:
        await _redis_pool.disconnect()
        logger.info("Redis connection pool closed.")

def get_redis_client() -> redis.Redis:
    """
    Gets a Redis client from the connection pool.

    Raises:
        ConnectionError: If the pool has not been initialized.

    Returns:
        An asynchronous Redis client instance.
    """
    if _redis_pool is None:
        raise ConnectionError("Redis connection pool is not initialized. Call 'init_cache_pool' first.")
    return redis.Redis(connection_pool=_redis_pool)

async def cache_get(key: str) -> Optional[Any]:
    """

    Retrieves a value from the cache.

    Args:
        key: The key to retrieve.

    Returns:
        The cached value if it exists, otherwise None.
    """
    try:
        client = get_redis_client()
        value = await client.get(key)
        logger.debug(f"Cache GET for key '{key}': {'Found' if value else 'Miss'}")
        return value
    except Exception as e:
        logger.error(f"Cache GET failed for key '{key}': {e}")
        return None

async def cache_set(key: str, value: Any, ttl_seconds: Optional[int] = 300):
    """
    Stores a value in the cache with an optional Time-To-Live (TTL).

    Args:
        key: The key to store the value under.
        value: The value to store. Must be serializable (str, bytes, int, float).
        ttl_seconds: The time in seconds until the key expires.
    """
    try:
        client = get_redis_client()
        await client.set(key, value, ex=ttl_seconds)
        logger.debug(f"Cache SET for key '{key}' with TTL: {ttl_seconds}s")
    except Exception as e:
        logger.error(f"Cache SET failed for key '{key}': {e}")

async def cache_delete(key: str) -> bool:
    """
    Deletes a key from the cache.

    Args:
        key: The key to delete.

    Returns:
        True if deletion was successful, False otherwise.
    """
    try:
        client = get_redis_client()
        await client.delete(key)
        logger.debug(f"Cache DELETE for key '{key}'")
        return True
    except Exception as e:
        logger.error(f"Cache DELETE failed for key '{key}': {e}")
        return False

# To integrate with FastAPI lifespan manager:
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     await init_cache_pool()
#     yield
#     await close_cache_pool()
