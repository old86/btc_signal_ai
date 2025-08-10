"""
Event-Driven Backtesting Engine.

This module provides a framework for backtesting trading strategies against
historical data. It simulates trade execution and tracks portfolio performance.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List

from src.app_core.logger import logger

class Portfolio:
    """
    Manages the portfolio state during a backtest, including cash,
    positions, and historical equity.
    """
    def __init__(self, initial_capital: float):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, float] = {} # {symbol: quantity}
        self.equity_curve = [] # List of portfolio values over time

    def update(self, timestamp: pd.Timestamp, current_prices: Dict[str, float]):
        """Updates the total value of the portfolio at a given timestamp."""
        total_value = self.cash
        for symbol, quantity in self.positions.items():
            total_value += quantity * current_prices.get(symbol, 0)
        self.equity_curve.append({"timestamp": timestamp, "value": total_value})

    def execute_trade(self, symbol: str, quantity: float, price: float, trade_cost: float = 0.001):
        """Executes a trade and updates cash and positions."""
        cost = quantity * price
        commission = abs(cost) * trade_cost

        self.cash -= (cost + commission)
        self.positions[symbol] = self.positions.get(symbol, 0) + quantity


class Backtester:
    """
    An event-driven backtesting engine.
    """
    def __init__(
        self,
        data: pd.DataFrame,
        strategy, # A BaseStrategy instance
        initial_capital: float = 100000.0
    ):
        self.data = data
        self.strategy = strategy
        self.initial_capital = initial_capital
        self.portfolio = Portfolio(initial_capital)
        self.trade_log = []
        logger.info(f"Backtester initialized for strategy: {self.strategy.name}")

    def run(self):
        """Runs the backtest from start to finish."""
        logger.info("Starting backtest run...")

        # 1. Generate all signals first
        signals = self.strategy.generate_signals(self.data)
        data_with_signals = self.data.join(signals)

        # 2. Iterate through each time step (event)
        for timestamp, row in data_with_signals.iterrows():
            current_prices = {"asset": row['close']} # Simplified for single asset
            self.portfolio.update(timestamp, current_prices)

            signal = row['signal']
            if signal == 1: # Buy signal
                # Simple position sizing: invest 10% of current equity
                investment_amount = self.portfolio.equity_curve[-1]['value'] * 0.1
                quantity_to_buy = investment_amount / row['close']
                self.portfolio.execute_trade("asset", quantity_to_buy, row['close'])
                self.trade_log.append(f"{timestamp}: BOUGHT {quantity_to_buy:.2f} at {row['close']:.2f}")

            elif signal == -1: # Sell signal
                # Simple logic: sell all shares
                if "asset" in self.portfolio.positions:
                    quantity_to_sell = self.portfolio.positions.pop("asset")
                    self.portfolio.execute_trade("asset", -quantity_to_sell, row['close'])
                    self.trade_log.append(f"{timestamp}: SOLD {quantity_to_sell:.2f} at {row['close']:.2f}")

        logger.info("Backtest run complete.")
        return self.calculate_performance()

    def calculate_performance(self) -> Dict[str, Any]:
        """Calculates and returns key performance metrics."""
        if not self.portfolio.equity_curve:
            logger.warning("Equity curve is empty, cannot calculate performance.")
            return {}

        equity_df = pd.DataFrame(self.portfolio.equity_curve).set_index("timestamp")
        equity_df['returns'] = equity_df['value'].pct_change()

        total_return = (equity_df['value'].iloc[-1] / self.initial_capital) - 1

        # Sharpe Ratio (assuming daily data and 252 trading days)
        sharpe_ratio = (equity_df['returns'].mean() / equity_df['returns'].std()) * np.sqrt(252) if equity_df['returns'].std() != 0 else 0

        # Max Drawdown
        rolling_max = equity_df['value'].cummax()
        daily_drawdown = (equity_df['value'] / rolling_max) - 1
        max_drawdown = daily_drawdown.min()

        results = {
            "Total Return (%)": total_return * 100,
            "Sharpe Ratio": sharpe_ratio,
            "Max Drawdown (%)": max_drawdown * 100,
            "Number of Trades": len(self.trade_log),
            "Final Portfolio Value": self.portfolio.equity_curve[-1]['value'],
        }

        logger.info(f"Performance Metrics: {results}")
        return results
