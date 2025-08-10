"""
Trend-Following Strategy Implementation.

This module implements a classic trend-following strategy based on
moving average crossovers.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any

from src.app_core.logger import logger
from .base_strategy import BaseStrategy

class MovingAverageCrossover(BaseStrategy):
    """
    A trend-following strategy based on the crossover of two simple moving averages (SMAs).
    - A "buy" signal is generated when the short-term SMA crosses above the long-term SMA.
    - A "sell" signal is generated when the short-term SMA crosses below the long-term SMA.
    """
    @property
    def name(self) -> str:
        return "MovingAverageCrossover"

    def _validate_params(self):
        """Validates the necessary parameters for this strategy."""
        required_params = ["short_window", "long_window", "price_column"]
        for param in required_params:
            if param not in self.params:
                raise ValueError(f"Missing required parameter for {self.name}: '{param}'")

        if self.params["short_window"] >= self.params["long_window"]:
            raise ValueError("For MovingAverageCrossover, short_window must be less than long_window.")

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generates trading signals based on SMA crossovers.

        Args:
            data: A pandas DataFrame containing at least a price column (e.g., 'close').

        Returns:
            A pandas DataFrame with a 'signal' column.
        """
        short_window = self.params["short_window"]
        long_window = self.params["long_window"]
        price_column = self.params["price_column"]

        if price_column not in data.columns:
            raise ValueError(f"Price column '{price_column}' not found in data.")

        logger.debug(f"Generating signals for {self.name} with short={short_window}, long={long_window}.")

        signals_df = pd.DataFrame(index=data.index)
        signals_df['signal'] = 0 # Default to Hold

        # Calculate moving averages
        signals_df['short_mavg'] = data[price_column].rolling(window=short_window, min_periods=1).mean()
        signals_df['long_mavg'] = data[price_column].rolling(window=long_window, min_periods=1).mean()

        # Create a 'position' column: 1 if short_mavg > long_mavg, -1 otherwise.
        # This indicates if we should be in a long or short position.
        signals_df['position'] = np.where(signals_df['short_mavg'] > signals_df['long_mavg'], 1, -1)

        # The signal is the difference in position from the previous day.
        # A change from -1 to 1 is a buy signal (1 - (-1) = 2, but we use 1).
        # A change from 1 to -1 is a sell signal (-1 - 1 = -2, but we use -1).
        signals_df['signal'] = signals_df['position'].diff()

        # Normalize signals to 1 (buy), -1 (sell), 0 (hold)
        signals_df['signal'] = np.where(signals_df['signal'] > 0, 1, np.where(signals_df['signal'] < 0, -1, 0))

        logger.info(f"Generated { (signals_df['signal'] != 0).sum() } signals for {self.name}.")

        # Return only the signal column, aligned with the original DataFrame's index.
        return signals_df[['signal']]
