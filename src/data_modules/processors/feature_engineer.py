"""
Feature Engineering Module.

This module is responsible for creating new features from cleaned data. These
features are then used by the machine learning models for prediction.
It uses libraries like pandas-ta to generate a wide range of technical indicators.
"""
import pandas as pd
import pandas_ta as ta
from typing import List

from src.app_core.logger import logger

class FeatureEngineer:
    """A collection of static methods for feature engineering tasks."""

    @staticmethod
    def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Adds a comprehensive set of technical indicators to a stock data DataFrame.

        Args:
            df: A pandas DataFrame with columns ['open', 'high', 'low', 'close', 'volume'].
                The DataFrame should be sorted by date in ascending order.

        Returns:
            The DataFrame with added technical indicator columns.
        """
        if not all(col in df.columns for col in ['open', 'high', 'low', 'close', 'volume']):
            raise ValueError("Input DataFrame must contain 'open', 'high', 'low', 'close', 'volume' columns.")

        logger.debug("Starting to add technical indicators.")
        df_featured = df.copy()

        # Use pandas_ta to add a custom strategy of indicators
        # This is more efficient than adding them one by one.
        custom_strategy = ta.Strategy(
            name="Common Indicators",
            description="A collection of common TA indicators",
            ta=[
                # Moving Averages
                {"kind": "sma", "length": 20},
                {"kind": "sma", "length": 50},
                {"kind": "ema", "length": 20},
                {"kind": "ema", "length": 50},
                # Momentum
                {"kind": "rsi", "length": 14},
                {"kind": "macd", "fast": 12, "slow": 26, "signal": 9},
                # Volatility
                {"kind": "bbands", "length": 20, "std": 2},
                {"kind": "atr", "length": 14},
                # Volume
                {"kind": "obv"},
            ]
        )

        # Append the indicators to the DataFrame
        df_featured.ta.strategy(custom_strategy)

        # pandas_ta might create columns with NaN values at the beginning.
        # It's often a good idea to drop these rows.
        initial_rows = len(df_featured)
        df_featured.dropna(inplace=True)
        rows_dropped = initial_rows - len(df_featured)

        logger.info(f"Added {len(df_featured.columns) - len(df.columns)} technical indicators.")
        if rows_dropped > 0:
            logger.info(f"Dropped {rows_dropped} rows with NaN values after feature generation.")

        return df_featured

    @staticmethod
    def add_time_based_features(df: pd.DataFrame, date_column: str = 'date') -> pd.DataFrame:
        """
        Adds time-based features from a datetime column.

        Args:
            df: The input pandas DataFrame.
            date_column: The name of the column containing datetime objects.

        Returns:
            The DataFrame with added time-based features.
        """
        if date_column not in df.columns:
            raise ValueError(f"Date column '{date_column}' not found in DataFrame.")

        logger.debug("Adding time-based features.")
        df_featured = df.copy()

        date_series = pd.to_datetime(df_featured[date_column])

        df_featured['day_of_week'] = date_series.dt.dayofweek
        df_featured['day_of_month'] = date_series.dt.day
        df_featured['week_of_year'] = date_series.dt.isocalendar().week.astype(int)
        df_featured['month_of_year'] = date_series.dt.month

        logger.info("Added time-based features: day_of_week, day_of_month, week_of_year, month_of_year.")

        return df_featured

    @staticmethod
    def create_future_target(df: pd.DataFrame, price_column: str = 'close', periods: int = 5) -> pd.DataFrame:
        """
        Creates a future target variable for supervised learning.
        The target is the percentage change in price 'periods' days into the future.

        Args:
            df: The input pandas DataFrame.
            price_column: The column to use for calculating the target.
            periods: The number of periods (days) to look into the future.

        Returns:
            The DataFrame with the 'target' column added.
        """
        logger.debug(f"Creating future target variable based on '{price_column}' over {periods} periods.")
        df_featured = df.copy()

        # Use shift(-periods) to get the price 'periods' days in the future
        future_price = df_featured[price_column].shift(-periods)

        # Calculate the percentage change
        df_featured['target'] = (future_price - df_featured[price_column]) / df_featured[price_column]

        # Drop rows where the target is NaN (the last 'periods' rows)
        df_featured.dropna(subset=['target'], inplace=True)

        logger.info(f"Created 'target' column.")
        return df_featured
