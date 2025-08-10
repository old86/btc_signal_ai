"""
Custom Decorators for the Application.

This module provides a collection of reusable decorators to standardize
common functionalities like logging, timing, error handling, and caching.
"""
import time
import functools
from typing import Callable, Any

from src.app_core.logger import logger
# from src.app_core.utils.cache_manager import cache_get, cache_set

def log_execution(func: Callable) -> Callable:
    """
    A decorator that logs the execution of a function, including its
    arguments and the result.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug(f"Entering '{func.__name__}' with args: {args}, kwargs: {kwargs}")
        try:
            result = func(*args, **kwargs)
            logger.debug(f"'{func.__name__}' returned: {result}")
            return result
        except Exception as e:
            logger.error(f"Exception in '{func.__name__}': {e}", exc_info=True)
            raise
    return wrapper

def time_execution(func: Callable) -> Callable:
    """
    A decorator that measures and logs the execution time of a function.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        total_time = end_time - start_time
        logger.info(f"Function '{func.__name__}' took {total_time:.4f} seconds to execute.")
        return result
    return wrapper

def async_time_execution(func: Callable) -> Callable:
    """
    An async-compatible decorator that measures and logs the execution time.
    """
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = await func(*args, **kwargs)
        end_time = time.perf_counter()
        total_time = end_time - start_time
        logger.info(f"Async function '{func.__name__}' took {total_time:.4f} seconds to execute.")
        return result
    return wrapper

def cache_result(ttl: int = 300):
    """
    A decorator to cache the result of a function for a specified TTL (Time To Live).
    Note: This is a simplified example. A real implementation would need to
    handle function arguments to create a unique cache key.

    Args:
        ttl: The time in seconds for which the result should be cached.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # A more robust key generation is needed in a real app
            cache_key = f"{func.__name__}:{args}:{kwargs}"

            # cached_value = await cache_get(cache_key)
            # if cached_value is not None:
            #     logger.debug(f"Returning cached result for '{func.__name__}' from key: {cache_key}")
            #     return cached_value

            result = await func(*args, **kwargs)

            # await cache_set(cache_key, result, ttl)
            logger.debug(f"Caching result for '{func.__name__}' with key: {cache_key}")

            return result
        return wrapper
    return decorator

@time_execution
@log_execution
def example_decorated_function(x: int, y: int) -> int:
    """An example function showing decorator stacking."""
    time.sleep(1)
    return x + y

# To run this example:
# if __name__ == '__main__':
#     example_decorated_function(5, 10)
