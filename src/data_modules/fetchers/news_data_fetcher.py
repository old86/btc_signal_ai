"""
News Data Fetcher.

This module provides high-level functions to fetch and parse news articles
from various sources using the underlying NewsAPIConnector.
"""
from typing import Optional, List
from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
import pandas as pd

from src.app_core.logger import logger
from src.data_modules.connectors import NewsAPIConnector

# --- Pydantic Model for a clean, structured Article ---
class Article(BaseModel):
    """A Pydantic model to represent a single, cleaned news article."""
    source_name: str
    author: Optional[str] = None
    title: str
    description: Optional[str] = None
    url: HttpUrl
    published_at: datetime
    content: Optional[str] = None
    query: Optional[str] = None # The query that found this article


class NewsDataFetcher:
    """
    A high-level fetcher for news articles and headlines.
    """
    def __init__(self):
        self.news_connector = NewsAPIConnector()
        logger.info("NewsDataFetcher initialized.")

    def _parse_articles(
        self,
        raw_articles: List[dict],
        query: Optional[str] = None
    ) -> List[Article]:
        """
        Parses a list of raw article dictionaries into a list of Article models.

        Args:
            raw_articles: The list of raw data from the API.
            query: The search query used, to add to the model.

        Returns:
            A list of validated and cleaned Article objects.
        """
        cleaned_articles = []
        if not raw_articles:
            return cleaned_articles

        for raw_article in raw_articles:
            try:
                article = Article(
                    source_name=raw_article.get("source", {}).get("name", "Unknown"),
                    author=raw_article.get("author"),
                    title=raw_article.get("title"),
                    description=raw_article.get("description"),
                    url=raw_article.get("url"),
                    published_at=raw_article.get("publishedAt"),
                    content=raw_article.get("content"),
                    query=query
                )
                cleaned_articles.append(article)
            except Exception as e:
                logger.warning(f"Failed to parse article due to validation error: {e}. Raw data: {raw_article}")

        return cleaned_articles

    async def fetch_articles_by_query(
        self,
        query: str,
        language: str = "en"
    ) -> List[Article]:
        """
        Fetches and parses articles for a specific search query.

        Args:
            query: The search term (e.g., a company name or topic).
            language: The language of the articles.

        Returns:
            A list of Article objects.
        """
        logger.info(f"Fetching news articles for query: '{query}'")
        raw_articles = await self.news_connector.get_everything(query=query, language=language)

        if raw_articles is None:
            return [] # Return empty list on error

        articles = self._parse_articles(raw_articles, query=query)
        logger.info(f"Successfully fetched and parsed {len(articles)} articles for query '{query}'.")
        return articles

    async def fetch_top_business_headlines(self, country: str = "us") -> List[Article]:
        """
        Fetches and parses top business headlines for a given country.

        Args:
            country: The 2-letter ISO country code.

        Returns:
            A list of Article objects.
        """
        logger.info(f"Fetching top business headlines for country: {country}")
        raw_articles = await self.news_connector.get_top_headlines(category="business", country=country)

        if raw_articles is None:
            return []

        articles = self._parse_articles(raw_articles)
        logger.info(f"Successfully fetched and parsed {len(articles)} business headlines for {country}.")
        return articles

    async def close_connectors(self):
        """Closes the underlying connector."""
        await self.news_connector.close()
        logger.info("Connector in NewsDataFetcher has been closed.")
