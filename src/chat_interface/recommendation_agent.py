"""
Recommendation Agent Module.

This module defines a specialized agent responsible for handling user queries
related to recommendations, such as trending stocks or news.
"""
from typing import List, Dict, Any

from src.app_core.logger import logger
from src.data_modules.fetchers import NewsDataFetcher
# from other_services import TickerAnalyticsService

class RecommendationAgent:
    """
    An agent focused on providing data-driven recommendations.
    """
    def __init__(self, user_id: int):
        """
        Initializes the RecommendationAgent.

        Args:
            user_id: The ID of the user asking for recommendations.
        """
        self.user_id = user_id
        self.news_fetcher = NewsDataFetcher()
        # self.analytics_service = TickerAnalyticsService()
        logger.info(f"RecommendationAgent instance created for user_id: {self.user_id}")

    async def handle(self, query: str) -> str:
        """
        Handles a recommendation-related query and generates a response.

        Args:
            query: The user's query.

        Returns:
            A string containing the recommendation or answer.
        """
        logger.debug(f"RecommendationAgent handling query: '{query}'")

        # --- Simple Intent Routing ---
        if "news" in query.lower():
            return await self._handle_news_recommendation(query)
        elif "trending" in query.lower() or "hot stocks" in query.lower():
            return await self._handle_trending_stocks_recommendation(query)
        else:
            return "I can provide recommendations on trending stocks or top news. What are you interested in?"

    async def _handle_news_recommendation(self, query: str) -> str:
        """Handles a query about top news."""
        try:
            headlines = await self.news_fetcher.fetch_top_business_headlines()
            if not headlines:
                return "I couldn't find any top business news at the moment."

            response = "Here are some of the top business headlines right now:\n"
            for i, article in enumerate(headlines[:3]): # Return top 3
                response += f"{i+1}. {article.title}\n"

            return response
        except Exception as e:
            logger.error(f"Error handling news recommendation: {e}", exc_info=True)
            return "I'm sorry, I had trouble fetching the latest news."

    async def _handle_trending_stocks_recommendation(self, query: str) -> str:
        """Handles a query about trending stocks."""
        try:
            # In a real system, this would come from a dedicated service that
            # analyzes market data, social media, etc.
            # trending_stocks = await self.analytics_service.get_trending_tickers()

            # Mock implementation
            trending_stocks = [
                {"symbol": "AI_CHIP_CO", "reason": "strong earnings report"},
                {"symbol": "EV_MAKER", "reason": "new product announcement"},
                {"symbol": "BIOTECH_LLC", "reason": "positive clinical trial results"},
            ]

            response = "Based on recent market activity, here are some trending stocks:\n"
            for stock in trending_stocks:
                response += f"- ${stock['symbol']}: Trending due to {stock['reason']}.\n"

            response += "\nPlease remember that this is not financial advice and you should do your own research."
            return response
        except Exception as e:
            logger.error(f"Error handling trending stocks recommendation: {e}", exc_info=True)
            return "I'm sorry, I had trouble identifying trending stocks."

    async def close_resources(self):
        """Closes any underlying resources like connectors."""
        await self.news_fetcher.close_connectors()
        logger.info("Resources for RecommendationAgent closed.")
