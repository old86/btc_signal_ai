"""
Data Modules Package.

This package is responsible for the entire data pipeline of the application,
including connecting to external APIs, fetching raw data, and processing it
into a clean, feature-rich format for the AI engine.
"""
# This file makes the 'data_modules' directory a Python package.

# Expose key classes from sub-packages for easier access.
from .fetchers import (
    StockDataFetcher,
    FinancialDataFetcher,
    NewsDataFetcher,
    EventFetcher,
    AlternativeDataFetcher,
    Article,
    EconomicEvent
)
from .processors import (
    DataCleaner,
    FeatureEngineer,
    DataValidator
)
from .sentiment_analyzer import SentimentAnalyzer
from .anomaly_detector import AnomalyDetector
