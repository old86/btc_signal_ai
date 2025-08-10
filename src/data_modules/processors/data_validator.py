"""
Data Validation Module.

This module is responsible for validating the integrity, format, and quality
of data at various stages of the pipeline. It uses the `pandera` library
to define and enforce data schemas.
"""
import pandas as pd
import pandera as pa
from pandera.errors import SchemaError

from src.app_core.logger import logger

class DataValidator:
    """
    A class for defining and applying data validation schemas using pandera.
    """
    def __init__(self):
        self.schemas = {
            "raw_stock_data": self._get_raw_stock_data_schema(),
            "featured_stock_data": self._get_featured_stock_data_schema(),
        }
        logger.info("DataValidator initialized with available schemas.")

    def _get_raw_stock_data_schema(self) -> pa.DataFrameSchema:
        """
        Defines the validation schema for raw stock data after fetching and parsing.
        """
        return pa.DataFrameSchema(
            columns={
                "date": pa.Column(pa.DateTime, nullable=False),
                "open": pa.Column(pa.Float, pa.Check.gt(0), nullable=False),
                "high": pa.Column(pa.Float, pa.Check.gt(0), nullable=False),
                "low": pa.Column(pa.Float, pa.Check.gt(0), nullable=False),
                "close": pa.Column(pa.Float, pa.Check.gt(0), nullable=False),
                "volume": pa.Column(pa.Int, pa.Check.ge(0), nullable=False),
            },
            # Ensure high is always the highest and low is the lowest price of the day
            checks=[
                pa.Check(lambda df: df["high"] >= df["open"]),
                pa.Check(lambda df: df["high"] >= df["close"]),
                pa.Check(lambda df: df["low"] <= df["open"]),
                pa.Check(lambda df: df["low"] <= df["close"]),
            ],
            index=pa.Index(pa.Int, unique=True),
            strict=False, # Allow other columns to exist
            ordered=False,
        )

    def _get_featured_stock_data_schema(self) -> pa.DataFrameSchema:
        """
        Defines the validation schema for data after feature engineering.
        This inherits from the raw schema and adds checks for new features.
        """
        raw_schema = self._get_raw_stock_data_schema()

        # Add checks for some of the new feature columns
        featured_schema = raw_schema.add_columns({
            "SMA_20": pa.Column(pa.Float, nullable=True),
            "RSI_14": pa.Column(pa.Float, pa.Check.in_range(0, 100), nullable=True),
            "target": pa.Column(pa.Float, nullable=False),
        })

        return featured_schema

    def validate(
        self,
        df: pd.DataFrame,
        schema_name: str,
        drop_invalid_rows: bool = False
    ) -> pd.DataFrame:
        """
        Validates a DataFrame against a predefined schema.

        Args:
            df: The pandas DataFrame to validate.
            schema_name: The name of the schema to use (e.g., "raw_stock_data").
            drop_invalid_rows: If True, rows that fail validation will be dropped.
                               If False, a SchemaError is raised.

        Returns:
            The validated (and possibly cleaned) DataFrame.

        Raises:
            SchemaError: If validation fails and `drop_invalid_rows` is False.
            ValueError: If the schema name is not found.
        """
        if schema_name not in self.schemas:
            raise ValueError(f"Schema '{schema_name}' not found. Available schemas: {list(self.schemas.keys())}")

        schema = self.schemas[schema_name]
        logger.info(f"Validating DataFrame against schema: '{schema_name}'")

        try:
            validated_df = schema.validate(df, lazy=True)
            logger.info(f"Validation successful for schema '{schema_name}'.")
            return validated_df
        except SchemaError as err:
            logger.error(f"Data validation failed for schema '{schema_name}'.")
            logger.error(f"Schema errors:\n{err.failure_cases}")

            if drop_invalid_rows:
                logger.warning("Dropping invalid rows from DataFrame.")
                # The 'index' in failure_cases contains the indices of invalid rows
                invalid_indices = err.failure_cases['index'].unique()
                cleaned_df = df.drop(index=invalid_indices)
                return cleaned_df
            else:
                raise err
