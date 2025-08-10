"""
Base Strategy Module.

This module defines the abstract base class (ABC) for all trading strategies.
All specific strategy implementations should inherit from `BaseStrategy` and
implement its required methods.
"""
from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any

class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies.
    """
    def __init__(self, strategy_params: Dict[str, Any]):
        """
        Initializes the strategy with its specific parameters.

        Args:
            strategy_params: A dictionary of parameters to configure the strategy
                             (e.g., {'short_window': 20, 'long_window': 50}).
        """
        self.params = strategy_params
        self._validate_params()

    @property
    @abstractmethod
    def name(self) -> str:
        """The unique name of the strategy."""
        pass

    @abstractmethod
    def _validate_params(self):
        """
        Validates the parameters provided during initialization.
        Raises ValueError if parameters are missing or invalid.
        """
        pass

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generates trading signals based on the input data.

        Args:
            data: A pandas DataFrame containing market data and technical indicators.
                  The DataFrame must be sorted by date in ascending order.

        Returns:
            A pandas DataFrame with a 'signal' column. The signal can be:
            -  1: Strong Buy / Go Long
            -  0: Hold / Do Nothing
            - -1: Strong Sell / Go Short
            The DataFrame index should be the same as the input data.
        """
        pass
