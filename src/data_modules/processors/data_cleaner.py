"""
Data Cleaning Module.

This module provides functions for cleaning and pre-processing raw data,
primarily in pandas DataFrames. It handles common issues like missing values,
outliers, and incorrect data types.
"""
import pandas as pd
from typing import List

from src.app_core.logger import logger

class DataCleaner:
    """A collection of static methods for data cleaning tasks."""

    @staticmethod
    def handle_missing_values(
        df: pd.DataFrame,
        columns: List[str],
        strategy: str = 'forward_fill'
    ) -> pd.DataFrame:
        """
        Handles missing values (NaN) in specified DataFrame columns.

        Args:
            df: The input pandas DataFrame.
            columns: A list of column names to process.
            strategy: The method to use for filling NaNs.
                      Options: 'forward_fill', 'backward_fill', 'mean', 'median', 'zero'.

        Returns:
            The DataFrame with missing values handled.
        """
        logger.debug(f"Handling missing values in columns {columns} with strategy '{strategy}'.")
        df_cleaned = df.copy()

        for col in columns:
            if col not in df_cleaned.columns:
                logger.warning(f"Column '{col}' not found in DataFrame for missing value handling.")
                continue

            if strategy == 'forward_fill':
                df_cleaned[col].fillna(method='ffill', inplace=True)
            elif strategy == 'backward_fill':
                df_cleaned[col].fillna(method='bfill', inplace=True)
            elif strategy == 'mean':
                df_cleaned[col].fillna(df_cleaned[col].mean(), inplace=True)
            elif strategy == 'median':
                df_cleaned[col].fillna(df_cleaned[col].median(), inplace=True)
            elif strategy == 'zero':
                df_cleaned[col].fillna(0, inplace=True)
            else:
                logger.warning(f"Unknown missing value strategy: '{strategy}'. Skipping column '{col}'.")

        return df_cleaned

    @staticmethod
    def remove_outliers_iqr(
        df: pd.DataFrame,
        column: str,
        threshold: float = 1.5
    ) -> pd.DataFrame:
        """
        Removes outliers from a specific column using the Interquartile Range (IQR) method.

        Args:
            df: The input pandas DataFrame.
            column: The name of the column to clean.
            threshold: The IQR threshold for identifying outliers.

        Returns:
            The DataFrame with outliers removed.
        """
        if column not in df.columns:
            logger.error(f"Column '{column}' not found for outlier removal.")
            return df

        logger.debug(f"Removing outliers from '{column}' using IQR method.")
        df_cleaned = df.copy()

        Q1 = df_cleaned[column].quantile(0.25)
        Q3 = df_cleaned[column].quantile(0.75)
        IQR = Q3 - Q1

        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR

        initial_rows = len(df_cleaned)
        df_cleaned = df_cleaned[
            (df_cleaned[column] >= lower_bound) & (df_cleaned[column] <= upper_bound)
        ]
        rows_removed = initial_rows - len(df_cleaned)

        if rows_removed > 0:
            logger.info(f"Removed {rows_removed} outliers from column '{column}'.")

        return df_cleaned

    @staticmethod
    def ensure_numeric_columns(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """
        Ensures that specified columns are of a numeric type.

        Args:
            df: The input pandas DataFrame.
            columns: A list of column names to convert.

        Returns:
            The DataFrame with corrected column types.
        """
        logger.debug(f"Ensuring numeric types for columns: {columns}")
        df_cleaned = df.copy()

        for col in columns:
            if col in df_cleaned.columns:
                df_cleaned[col] = pd.to_numeric(df_cleaned[col], errors='coerce')
            else:
                logger.warning(f"Column '{col}' not found for numeric conversion.")

        return df_cleaned
