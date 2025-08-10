"""
API Connector for Alpha Vantage.

This module provides a low-level, asynchronous client for making requests to the
Alpha Vantage API. It handles request signing, error handling, and basic
rate limiting.
"""
import httpx
from typing import Dict, Any, Optional

from src.app_core.config import settings
from src.app_core.logger import logger
from src.app_core.utils.decorators import async_time_execution

class AlphaVantageConnector:
    """
    An asynchronous wrapper for the Alpha Vantage API.
    """
    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.api_keys.ALPHA_VANTAGE_API_KEY
        if not self.api_key:
            raise ValueError("Alpha Vantage API key is not configured.")

        # Use httpx.AsyncClient for connection pooling and async requests
        self.client = httpx.AsyncClient(base_url=self.BASE_URL, timeout=30.0)
        logger.info("AlphaVantageConnector initialized.")

    @async_time_execution
    async def get_request(self, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Makes a GET request to the Alpha Vantage API.

        Args:
            params: A dictionary of query parameters for the API call.

        Returns:
            A dictionary containing the JSON response, or None if an error occurs.
        """
        all_params = {"apikey": self.api_key, **params}
        function_name = params.get("function", "UNKNOWN")
        logger.debug(f"Requesting '{function_name}' from Alpha Vantage.")

        try:
            response = await self.client.get("", params=all_params)
            response.raise_for_status()  # Raise an exception for 4xx or 5xx status codes

            data = response.json()

            # Alpha Vantage specific error handling
            if "Error Message" in data:
                logger.error(f"Alpha Vantage API Error for '{function_name}': {data['Error Message']}")
                return None
            if "Information" in data:
                # This often indicates a rate limit message in the free tier
                logger.warning(f"Alpha Vantage API Info for '{function_name}': {data['Information']}")

            return data

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred while calling Alpha Vantage: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error occurred while calling Alpha Vantage: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred in AlphaVantageConnector: {e}", exc_info=True)
            return None

    async def get_daily_adjusted(self, symbol: str, output_size: str = "compact") -> Optional[Dict[str, Any]]:
        """
        Fetches daily time series data with dividends and splits.

        Args:
            symbol: The stock symbol.
            output_size: 'compact' for the latest 100 data points, 'full' for the full history.

        Returns:
            The JSON response from the API.
        """
        params = {
            "function": "TIME_SERIES_DAILY_ADJUSTED",
            "symbol": symbol,
            "outputsize": output_size,
        }
        return await self.get_request(params)

    async def get_company_overview(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Fetches fundamental company data.

        Args:
            symbol: The stock symbol.

        Returns:
            The JSON response from the API.
        """
        params = {
            "function": "OVERVIEW",
            "symbol": symbol,
        }
        return await self.get_request(params)

    async def close(self):
        """Closes the underlying HTTP client."""
        await self.client.aclose()
        logger.info("AlphaVantageConnector client closed.")
