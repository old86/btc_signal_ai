"""
Economic Event Fetcher.

This module provides high-level functions to fetch and parse economic calendar
events using the underlying EconomicEventConnector.
"""
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime, date

from src.app_core.logger import logger
from src.data_modules.connectors import EconomicEventConnector

# --- Pydantic Model for a clean, structured Economic Event ---
class EconomicEvent(BaseModel):
    """A Pydantic model to represent a single, cleaned economic event."""
    timestamp: datetime
    country: str
    event_name: str
    importance: int  # e.g., 1 (low), 2 (medium), 3 (high)
    actual: Optional[str] = None
    forecast: Optional[str] = None
    previous: Optional[str] = None


class EventFetcher:
    """
    A high-level fetcher for economic calendar events.
    """
    def __init__(self):
        self.event_connector = EconomicEventConnector()
        logger.info("EventFetcher initialized.")

    def _parse_events(self, raw_events: List[dict]) -> List[EconomicEvent]:
        """
        Parses a list of raw event dictionaries into a list of EconomicEvent models.
        """
        cleaned_events = []
        if not raw_events:
            return cleaned_events

        for raw_event in raw_events:
            try:
                # The keys used here ('date', 'country', etc.) are placeholders
                # and would need to be mapped to the actual keys from the API response.
                event = EconomicEvent(
                    timestamp=raw_event.get("date"),
                    country=raw_event.get("country"),
                    event_name=raw_event.get("title"),
                    importance=raw_event.get("importance"),
                    actual=raw_event.get("actual"),
                    forecast=raw_event.get("forecast"),
                    previous=raw_event.get("previous"),
                )
                cleaned_events.append(event)
            except Exception as e:
                logger.warning(f"Failed to parse economic event due to validation error: {e}. Raw data: {raw_event}")

        return cleaned_events

    async def fetch_events_for_date_range(
        self,
        start_date: date,
        end_date: date,
        min_importance: int = 2
    ) -> List[EconomicEvent]:
        """
        Fetches and parses economic events for a given date range and importance level.

        Args:
            start_date: The start of the date range.
            end_date: The end of the date range.
            min_importance: The minimum importance level to fetch (e.g., 2 for medium and high).

        Returns:
            A list of EconomicEvent objects.
        """
        logger.info(f"Fetching economic events from {start_date} to {end_date} with min importance {min_importance}.")
        raw_events = await self.event_connector.get_events(
            start_date=start_date,
            end_date=end_date,
            importance=min_importance
        )

        if raw_events is None:
            return []

        events = self._parse_events(raw_events)
        logger.info(f"Successfully fetched and parsed {len(events)} economic events.")
        return events

    async def close_connectors(self):
        """Closes the underlying connector."""
        await self.event_connector.close()
        logger.info("Connector in EventFetcher has been closed.")
