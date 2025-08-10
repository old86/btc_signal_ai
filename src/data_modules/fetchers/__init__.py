"""
Fetchers Package.

This package contains high-level data fetchers. Fetchers use one or more
low-level connectors to retrieve data and then parse, clean, and format it
into a consistent structure (e.g., pandas DataFrames or Pydantic models)
that the rest of the application can use.
"""
# This file makes the 'fetchers' directory a Python package.

from .stock_data_fetcher import StockDataFetcher
from .financial_data_fetcher import FinancialDataFetcher
from .news_data_fetcher import NewsDataFetcher, Article
from .event_fetcher import EventFetcher, EconomicEvent
from .alternative_data_fetcher import AlternativeDataFetcher, SocialMediaPost
