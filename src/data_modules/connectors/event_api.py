"""
API Connector for Economic Events.

This module provides a client for fetching data about scheduled economic events
from a financial calendar provider (e.g., a third-party API like a financial
data provider's calendar endpoint).
"""
import httpx
from typing import Dict, Any, Optional, List
from datetime import date

from src.app_core.config import settings
from src.app_core.logger import logger
from src.app_core.utils.decorators import async_time_execution

class EconomicEventConnector:
    """
    An asynchronous wrapper for a generic economic calendar API.
    """
    # This URL is a placeholder and would be specific to the provider.
    BASE_URL = "https://api.economic-calendar-provider.com/v1/"

    def __init__(self, api_key: Optional[str] = None):
        # Assuming the provider uses an API key for authentication.
        self.api_key = api_key or settings.api_keys.get("ECONOMIC_EVENT_API_KEY")
        if not self.api_key:
            raise ValueError("Economic event API key is not configured.")

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            params={"apiKey": self.api_key},
            timeout=30.0
        )
        logger.info("EconomicEventConnector initialized.")

    @async_time_execution
    async def get_events(
        self,
        start_date: date,
        end_date: date,
        countries: Optional[List[str]] = None,
        importance: Optional[int] = None
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Fetches economic events within a given date range.

        Args:
            start_date: The start of the date range.
            end_date: The end of the date range.
            countries: A list of country codes (e.g., ["US", "EU", "CN"]).
            importance: A minimum importance level (e.g., 1 for low, 3 for high).

        Returns:
            A list of event dictionaries, or None on error.
        """
        params = {
            "from": start_date.isoformat(),
            "to": end_date.isoformat(),
        }
        if countries:
            params["country"] = ",".join(countries)
        if importance:
            params["importance"] = importance

        logger.debug(f"Requesting economic events with params: {params}")

        try:
            # The endpoint name 'events' is a placeholder.
            response = await self.client.get("events", params=params)
            response.raise_for_status()

            # The structure of the response is highly dependent on the provider.
            # We assume the events are in a list under a key, e.g., 'events'.
            data = response.json()
            return data.get("events", [])

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred while calling Economic Event API: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error occurred while calling Economic Event API: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred in EconomicEventConnector: {e}", exc_info=True)
            return None

    async def close(self):
        """Closes the underlying HTTP client."""
        await self.client.aclose()
        logger.info("EconomicEventConnector client closed.")
