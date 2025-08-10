"""
General Helper and Utility Functions.

This module contains a collection of miscellaneous helper functions that can be
reused throughout the application.
"""
import re
from datetime import datetime, timezone
from typing import Any, Optional
from decimal import Decimal, InvalidOperation

def get_utc_now() -> datetime:
    """Returns the current time in UTC."""
    return datetime.now(timezone.utc)

def format_currency(value: Decimal, precision: str = "0.01") -> str:
    """
    Formats a Decimal value into a currency string.

    Args:
        value: The Decimal value to format.
        precision: The quantization precision.

    Returns:
        A formatted string, e.g., "1,234.56".
    """
    if not isinstance(value, Decimal):
        raise TypeError("Value must be a Decimal.")

    return f"{value:,.{precision[2:]}f}"

def to_decimal(value: Any, default: Optional[Decimal] = None) -> Optional[Decimal]:
    """
    Safely converts a value to a Decimal.

    Args:
        value: The value to convert (can be str, int, float, etc.).
        default: The value to return if conversion fails.

    Returns:
        A Decimal object or the default value.
    """
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return default

def is_valid_symbol(symbol: str) -> bool:
    """

    Validates if a stock symbol has a valid format (e.g., 1-5 uppercase letters).

    Args:
        symbol: The stock symbol string.

    Returns:
        True if the symbol format is valid, False otherwise.
    """
    if not isinstance(symbol, str):
        return False
    # A simple regex for typical US stock symbols. This would need to be
    # adapted for international markets.
    return re.match(r'^[A-Z]{1,5}$', symbol) is not None

def generate_cache_key(prefix: str, *args, **kwargs) -> str:
    """
    Generates a consistent cache key from a prefix and function arguments.

    Args:
        prefix: A prefix to identify the function or data type.
        *args: Positional arguments.
        **kwargs: Keyword arguments.

    Returns:
        A string suitable for use as a cache key.
    """
    # Normalize arguments to ensure consistent key generation
    args_str = ":".join(map(str, args))
    kwargs_str = ":".join(f"{k}={v}" for k, v in sorted(kwargs.items()))

    return f"{prefix}:{args_str}:{kwargs_str}"

# Example Usage
if __name__ == "__main__":
    from src.app_core.logger import logger

    logger.info(f"Current UTC time: {get_utc_now()}")

    amount = to_decimal("1234567.896")
    if amount:
        logger.info(f"Formatted currency: {format_currency(amount, '0.00')}")

    logger.info(f"Is 'AAPL' a valid symbol? {is_valid_symbol('AAPL')}")
    logger.info(f"Is 'aapl' a valid symbol? {is_valid_symbol('aapl')}")
    logger.info(f"Is 'GOOGL' a valid symbol? {is_valid_symbol('GOOGL')}")
    logger.info(f"Is 'INVALID_SYMBOL' a valid symbol? {is_valid_symbol('INVALID_SYMBOL')}")

    key = generate_cache_key("stock_data", "AAPL", period="1d")
    logger.info(f"Generated cache key: {key}")
