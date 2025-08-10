"""
API Connector for a Generic News Provider.

This module provides a low-level client for fetching news articles and headlines
from a news API (e.g., NewsAPI.org, GNews, etc.).
"""
import httpx
from typing import Dict, Any, Optional, List

from src.app_core.config import settings
from src.app_core.logger import logger
from src.app_core.utils.decorators import async_time_execution

class NewsAPIConnector:
    """
    An asynchronous wrapper for a generic news API.
    This example is loosely based on the structure of NewsAPI.org.
    """
    # The base URL would change depending on the provider.
    BASE_URL = "https://newsapi.org/v2/"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.api_keys.NEWS_API_KEY
        if not self.api_key:
            raise ValueError("News API key is not configured.")

        # The API key can be sent as a header or a query parameter,
        # depending on the provider.
        self.headers = {"X-Api-Key": self.api_key}
        self.client = httpx.AsyncClient(base_url=self.BASE_URL, headers=self.headers, timeout=30.0)
        logger.info("NewsAPIConnector initialized.")

    @async_time_execution
    async def get_request(self, endpoint: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Makes a GET request to the News API.

        Args:
            endpoint: The API endpoint to hit (e.g., 'everything', 'top-headlines').
            params: A dictionary of query parameters.

        Returns:
            A dictionary containing the JSON response, or None if an error occurs.
        """
        logger.debug(f"Requesting '{endpoint}' from News API with params: {params}")

        try:
            response = await self.client.get(endpoint, params=params)
            response.raise_for_status()

            data = response.json()
            if data.get("status") != "ok":
                error_message = data.get("message", "Unknown API error")
                logger.error(f"News API Error: {error_message}")
                return None

            return data

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred while calling News API: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error occurred while calling News API: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred in NewsAPIConnector: {e}", exc_info=True)
            return None

    async def get_everything(
        self,
        query: str,
        sources: Optional[List[str]] = None,
        language: str = "en"
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Searches for articles across a wide range of sources.

        Args:
            query: The search query (e.g., "Apple stock", "inflation").
            sources: A list of source identifiers to search in.
            language: The language of the articles.

        Returns:
            A list of article dictionaries, or None on error.
        """
        params = {
            "q": query,
            "language": language,
        }
        if sources:
            params["sources"] = ",".join(sources)

        response_data = await self.get_request("everything", params)
        return response_data.get("articles") if response_data else None

    async def get_top_headlines(
        self,
        category: Optional[str] = None,
        country: str = "us"
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Fetches top headlines for a specific category or country.

        Args:
            category: The category (e.g., 'business', 'technology').
            country: The 2-letter ISO 3166-1 code of the country.

        Returns:
            A list of article dictionaries, or None on error.
        """
        params = {"country": country}
        if category:
            params["category"] = category

        response_data = await self.get_request("top-headlines", params)
        return response_data.get("articles") if response_data else None

    async def close(self):
        """Closes the underlying HTTP client."""
        await self.client.aclose()
        logger.info("NewsAPIConnector client closed.")
