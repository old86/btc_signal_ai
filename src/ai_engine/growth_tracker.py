"""
Portfolio Growth and Performance Tracker.

This module is responsible for tracking, analyzing, and reporting on the
performance of the user's portfolio and the strategies employed.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any

from src.app_core.logger import logger

class GrowthTracker:
    """
    Analyzes a portfolio's equity curve and trade log to produce
    detailed performance reports.
    """
    def __init__(self, equity_curve: pd.DataFrame, trade_log: List[Dict[str, Any]]):
        """
        Initializes the GrowthTracker.

        Args:
            equity_curve: A DataFrame with 'timestamp' as index and 'value' as a column,
                          representing portfolio value over time.
            trade_log: A list of dictionaries, where each dict represents a trade.
        """
        if equity_curve.empty:
            raise ValueError("Equity curve cannot be empty.")

        self.equity_curve = equity_curve
        self.trade_log = trade_log
        self.returns = self.equity_curve['value'].pct_change().fillna(0)
        logger.info("GrowthTracker initialized.")

    def get_summary_statistics(self) -> Dict[str, Any]:
        """
        Calculates and returns a dictionary of overall performance summary statistics.
        """
        initial_capital = self.equity_curve['value'].iloc[0]
        final_value = self.equity_curve['value'].iloc[-1]

        total_return = (final_value / initial_capital) - 1

        # Max Drawdown
        rolling_max = self.equity_curve['value'].cummax()
        drawdown = (self.equity_curve['value'] / rolling_max) - 1
        max_drawdown = drawdown.min()

        # Sharpe Ratio (annualized, assuming daily data)
        sharpe_ratio = (self.returns.mean() / self.returns.std()) * np.sqrt(252) if self.returns.std() != 0 else 0

        # Calmar Ratio
        calmar_ratio = (total_return / abs(max_drawdown)) if max_drawdown != 0 else 0

        summary = {
            "Initial Capital": initial_capital,
            "Final Value": final_value,
            "Total Return (%)": total_return * 100,
            "Max Drawdown (%)": max_drawdown * 100,
            "Sharpe Ratio": sharpe_ratio,
            "Calmar Ratio": calmar_ratio,
            "Total Trades": len(self.trade_log),
        }

        logger.info("Generated summary performance statistics.")
        return summary

    def get_rolling_performance(self, window: int = 30) -> pd.DataFrame:
        """
        Calculates rolling performance metrics.

        Args:
            window: The rolling window size in periods (days).

        Returns:
            A DataFrame containing rolling metrics.
        """
        logger.debug(f"Calculating rolling performance with a {window}-period window.")
        rolling_df = pd.DataFrame(index=self.returns.index)

        # Rolling Sharpe Ratio
        rolling_mean = self.returns.rolling(window=window).mean()
        rolling_std = self.returns.rolling(window=window).std()
        rolling_df['rolling_sharpe'] = (rolling_mean / rolling_std) * np.sqrt(252)

        # Rolling Volatility
        rolling_df['rolling_volatility'] = self.returns.rolling(window=window).std() * np.sqrt(252)

        return rolling_df.dropna()

    def analyze_trades(self) -> Dict[str, Any]:
        """
        Analyzes the trade log to calculate trade-specific metrics.
        """
        if not self.trade_log:
            return {}

        # This requires a more detailed trade log (e.g., entry/exit price and time)
        # For this skeleton, we'll return placeholder stats.
        trade_stats = {
            "Win Rate (%)": 55.0, # Placeholder
            "Average Win ($)": 150.0, # Placeholder
            "Average Loss ($)": -120.0, # Placeholder
            "Profit Factor": 1.5, # Placeholder (Total Winnings / Total Losses)
        }

        logger.info("Generated trade analysis statistics.")
        return trade_stats
