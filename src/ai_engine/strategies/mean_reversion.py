"""
Mean-Reversion Strategy Implementation.

This module implements a mean-reversion strategy using Bollinger Bands.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any

from src.app_core.logger import logger
from .base_strategy import BaseStrategy

class BollingerBandsMeanReversion(BaseStrategy):
    """
    A mean-reversion strategy that uses Bollinger Bands.
    - A "buy" signal is generated when the price touches or crosses below the lower band.
    - A "sell" signal is generated when the price touches or crosses above the upper band.
    - A "hold" or "exit" signal can be considered when the price crosses the middle band.
    """
    @property
    def name(self) -> str:
        return "BollingerBandsMeanReversion"

    def _validate_params(self):
        """Validates the necessary parameters for this strategy."""
        required_params = ["window", "std_dev", "price_column"]
        for param in required_params:
            if param not in self.params:
                raise ValueError(f"Missing required parameter for {self.name}: '{param}'")

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generates trading signals based on Bollinger Bands.

        Args:
            data: A pandas DataFrame containing at least a price column (e.g., 'close').

        Returns:
            A pandas DataFrame with a 'signal' column.
        """
        window = self.params["window"]
        std_dev = self.params["std_dev"]
        price_column = self.params["price_column"]

        if price_column not in data.columns:
            raise ValueError(f"Price column '{price_column}' not found in data.")

        logger.debug(f"Generating signals for {self.name} with window={window}, std_dev={std_dev}.")

        signals_df = pd.DataFrame(index=data.index)
        signals_df['signal'] = 0 # Default to Hold
        price = data[price_column]

        # Calculate Bollinger Bands
        signals_df['middle_band'] = price.rolling(window=window).mean()
        signals_df['std_dev'] = price.rolling(window=window).std()
        signals_df['upper_band'] = signals_df['middle_band'] + (signals_df['std_dev'] * std_dev)
        signals_df['lower_band'] = signals_df['middle_band'] - (signals_df['std_dev'] * std_dev)

        # Generate signals
        # Buy signal: price crosses below the lower band
        buy_condition = (price < signals_df['lower_band']) & (price.shift(1) >= signals_df['lower_band'].shift(1))

        # Sell signal: price crosses above the upper band
        sell_condition = (price > signals_df['upper_band']) & (price.shift(1) <= signals_df['upper_band'].shift(1))

        signals_df.loc[buy_condition, 'signal'] = 1
        signals_df.loc[sell_condition, 'signal'] = -1

        logger.info(f"Generated { (signals_df['signal'] != 0).sum() } signals for {self.name}.")

        # Return only the signal column
        return signals_df[['signal']]
