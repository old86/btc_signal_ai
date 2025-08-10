"""
Volatility Scalping Strategy Implementation.

This module implements a scalping strategy that aims to profit from
small price movements by using volatility indicators like ATR to set
dynamic profit targets and stop-losses.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any

from src.app_core.logger import logger
from .base_strategy import BaseStrategy

class VolatilityScalping(BaseStrategy):
    """
    A short-term scalping strategy using ATR for dynamic trade management.

    This is a simplified example. A true scalping strategy would likely operate
    on intraday data (e.g., 1-minute or 5-minute bars) and require a more
    complex entry signal. Here, we'll use a simple moving average crossover
    for entry signals but add ATR-based exits.
    """
    @property
    def name(self) -> str:
        return "VolatilityScalping"

    def _validate_params(self):
        """Validates the necessary parameters for this strategy."""
        required_params = ["entry_ma_window", "atr_window", "atr_multiplier_tp", "atr_multiplier_sl"]
        for param in required_params:
            if param not in self.params:
                raise ValueError(f"Missing required parameter for {self.name}: '{param}'")

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generates entry signals and calculates dynamic exit levels.

        Note: This implementation generates entry signals. In a real system,
        the exit logic (take-profit/stop-loss) would be handled by the
        execution engine tracking open positions, not by generating new signals.
        This file demonstrates the *calculation* of those levels.

        Args:
            data: DataFrame with 'high', 'low', 'close' columns.

        Returns:
            A DataFrame with entry signals and calculated exit levels.
        """
        entry_ma = self.params["entry_ma_window"]
        atr_window = self.params["atr_window"]
        tp_multiplier = self.params["atr_multiplier_tp"] # Take-Profit
        sl_multiplier = self.params["atr_multiplier_sl"] # Stop-Loss

        logger.debug(f"Generating signals for {self.name} with params: {self.params}.")

        signals_df = pd.DataFrame(index=data.index)

        # 1. Calculate Entry Signals (using a simple SMA for this example)
        signals_df['entry_ma'] = data['close'].rolling(window=entry_ma).mean()
        signals_df['signal'] = np.where(data['close'] > signals_df['entry_ma'], 1, -1)
        # We only want the crossover point
        signals_df['signal'] = signals_df['signal'].diff()
        signals_df['signal'] = np.where(signals_df['signal'] > 0, 1, np.where(signals_df['signal'] < 0, -1, 0))

        # 2. Calculate Exit Levels using ATR
        # Use pandas-ta to calculate ATR
        try:
            import pandas_ta as ta
            signals_df.ta.atr(length=atr_window, append=True)
            atr_col_name = f"ATRr_{atr_window}" # pandas-ta default name
        except ImportError:
            logger.warning("pandas-ta not installed. Cannot calculate ATR for VolatilityScalping.")
            signals_df[atr_col_name] = 1.0 # Fallback

        # Calculate dynamic take-profit and stop-loss levels from the entry price
        signals_df['take_profit_long'] = data['close'] + (signals_df[atr_col_name] * tp_multiplier)
        signals_df['stop_loss_long'] = data['close'] - (signals_df[atr_col_name] * sl_multiplier)

        signals_df['take_profit_short'] = data['close'] - (signals_df[atr_col_name] * tp_multiplier)
        signals_df['stop_loss_short'] = data['close'] + (signals_df[atr_col_name] * sl_multiplier)

        logger.info(f"Generated { (signals_df['signal'] != 0).sum() } entry signals for {self.name}.")

        # Return signals and exit levels. The execution engine would use these.
        return signals_df[['signal', 'take_profit_long', 'stop_loss_long', 'take_profit_short', 'stop_loss_short']]
