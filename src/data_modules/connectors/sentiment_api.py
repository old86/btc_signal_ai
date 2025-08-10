"""
API Connector for an External Sentiment Analysis Service.

This module provides a client for sending text to a third-party AI service
and receiving sentiment analysis results (e.g., positive, negative, neutral,
and a confidence score).
"""
import httpx
from typing import Dict, Any, Optional, List, Tuple

from src.app_core.config import settings
from src.app_core.logger import logger
from src.app_core.utils.decorators import async_time_execution

class SentimentAPIConnector:
    """
    An asynchronous wrapper for a generic sentiment analysis API.
    """
    # This URL is a placeholder.
    BASE_URL = "https://api.sentiment-provider.com/v1/"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.api_keys.get("SENTIMENT_API_KEY")
        if not self.api_key:
            raise ValueError("Sentiment analysis API key is not configured.")

        self.headers = {"Authorization": f"Bearer {self.api_key}"}
        self.client = httpx.AsyncClient(base_url=self.BASE_URL, headers=self.headers, timeout=60.0)
        logger.info("SentimentAPIConnector initialized.")

    @async_time_execution
    async def analyze_sentiment_single(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Analyzes the sentiment of a single piece of text.

        Args:
            text: The text to analyze.

        Returns:
            A dictionary with sentiment results (e.g., {'label': 'positive', 'score': 0.98}),
            or None on error.
        """
        logger.debug("Requesting single-text sentiment analysis.")
        payload = {"text": text}

        try:
            # Endpoint name 'analyze' is a placeholder.
            response = await self.client.post("analyze", json=payload)
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred while calling Sentiment API: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error occurred while calling Sentiment API: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred in SentimentAPIConnector: {e}", exc_info=True)
            return None

    @async_time_execution
    async def analyze_sentiment_batch(self, texts: List[str]) -> Optional[List[Dict[str, Any]]]:
        """
        Analyzes the sentiment of a batch of texts in a single API call.
        This is generally more efficient than making multiple single requests.

        Args:
            texts: A list of texts to analyze.

        Returns:
            A list of sentiment result dictionaries, or None on error.
        """
        if not texts:
            return []

        logger.debug(f"Requesting batch sentiment analysis for {len(texts)} texts.")
        payload = {"texts": texts}

        try:
            # Endpoint name 'analyze-batch' is a placeholder.
            response = await self.client.post("analyze-batch", json=payload)
            response.raise_for_status()

            # Assuming the response is a list of results in the same order.
            data = response.json()
            return data.get("results", [])

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred during batch sentiment analysis: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error occurred during batch sentiment analysis: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred in SentimentAPIConnector: {e}", exc_info=True)
            return None

    async def close(self):
        """Closes the underlying HTTP client."""
        await self.client.aclose()
        logger.info("SentimentAPIConnector client closed.")
