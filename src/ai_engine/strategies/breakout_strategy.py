"""
Breakout Strategy Implementation.

This module implements a breakout strategy, which generates signals when the
price moves outside a defined support or resistance level.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any

from src.app_core.logger import logger
from .base_strategy import BaseStrategy

class DonchianChannelBreakout(BaseStrategy):
    """
    A breakout strategy using Donchian Channels.
    - A "buy" signal is generated when the price breaks above the upper channel (N-period high).
    - A "sell" signal is generated when the price breaks below the lower channel (N-period low).
    """
    @property
    def name(self) -> str:
        return "DonchianChannelBreakout"

    def _validate_params(self):
        """Validates the necessary parameters for this strategy."""
        required_params = ["window", "price_column_high", "price_column_low", "price_column_close"]
        for param in required_params:
            if param not in self.params:
                raise ValueError(f"Missing required parameter for {self.name}: '{param}'")

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generates trading signals based on Donchian Channel breakouts.

        Args:
            data: A pandas DataFrame containing high, low, and close price columns.

        Returns:
            A pandas DataFrame with a 'signal' column.
        """
        window = self.params["window"]
        high_col = self.params["price_column_high"]
        low_col = self.params["price_column_low"]
        close_col = self.params["price_column_close"]

        required_cols = [high_col, low_col, close_col]
        if not all(col in data.columns for col in required_cols):
            raise ValueError(f"Required price columns not found in data: {required_cols}")

        logger.debug(f"Generating signals for {self.name} with window={window}.")

        signals_df = pd.DataFrame(index=data.index)
        signals_df['signal'] = 0 # Default to Hold

        # Calculate Donchian Channels
        signals_df['upper_channel'] = data[high_col].rolling(window=window).max()
        signals_df['lower_channel'] = data[low_col].rolling(window=window).min()

        # Shift channels by 1 period to avoid lookahead bias.
        # We want to compare today's price with yesterday's channel.
        signals_df['upper_channel'] = signals_df['upper_channel'].shift(1)
        signals_df['lower_channel'] = signals_df['lower_channel'].shift(1)

        # Generate signals
        buy_condition = data[close_col] > signals_df['upper_channel']
        sell_condition = data[close_col] < signals_df['lower_channel']

        signals_df.loc[buy_condition, 'signal'] = 1
        signals_df.loc[sell_condition, 'signal'] = -1

        logger.info(f"Generated { (signals_df['signal'] != 0).sum() } signals for {self.name}.")

        return signals_df[['signal']]
