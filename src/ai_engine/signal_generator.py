"""
Signal Generation Module.

This module orchestrates the process of generating trading signals. It takes
market data, applies one or more trading strategies, and produces a final
set of trading signals.
"""
import pandas as pd
from typing import List, Dict, Any

from src.app_core.logger import logger
from src.ai_engine.strategies import STRATEGY_REGISTRY, BaseStrategy
# from src.data_modules.processors import FeatureEngineer

class SignalGenerator:
    """
    Orchestrates the signal generation process.
    """
    def __init__(self, active_strategies: List[Dict[str, Any]]):
        """
        Initializes the SignalGenerator with a list of active strategies
        and their parameters.

        Args:
            active_strategies: A list of strategy configurations.
                e.g., [
                    {'name': 'MovingAverageCrossover', 'params': {'short_window': 20, 'long_window': 50}},
                    {'name': 'BollingerBandsMeanReversion', 'params': {'window': 20, 'std_dev': 2}}
                ]
        """
        self.strategies: List[BaseStrategy] = self._load_strategies(active_strategies)
        logger.info(f"SignalGenerator initialized with {len(self.strategies)} strategies.")

    def _load_strategies(self, strategy_configs: List[Dict[str, Any]]) -> List[BaseStrategy]:
        """Loads strategy instances from a configuration list."""
        loaded_strategies = []
        for config in strategy_configs:
            name = config.get("name")
            params = config.get("params", {})
            if name in STRATEGY_REGISTRY:
                strategy_class = STRATEGY_REGISTRY[name]
                try:
                    loaded_strategies.append(strategy_class(strategy_params=params))
                    logger.debug(f"Successfully loaded strategy: {name}")
                except ValueError as e:
                    logger.error(f"Failed to load strategy '{name}': {e}", exc_info=True)
            else:
                logger.warning(f"Strategy '{name}' not found in registry. Skipping.")
        return loaded_strategies

    def generate_signals_for_asset(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generates and aggregates signals for a single asset's data.

        Args:
            data: A pandas DataFrame containing the market data for one asset,
                  including any necessary features/indicators.

        Returns:
            A DataFrame with a final, aggregated signal.
        """
        if not self.strategies:
            logger.warning("No strategies loaded, cannot generate signals.")
            return pd.DataFrame(0, index=data.index, columns=['final_signal'])

        all_signals = pd.DataFrame(index=data.index)

        # Generate signals for each strategy
        for strategy in self.strategies:
            try:
                signal_df = strategy.generate_signals(data)
                all_signals[strategy.name] = signal_df['signal']
            except Exception as e:
                logger.error(f"Error generating signals for strategy '{strategy.name}': {e}", exc_info=True)

        # Aggregate the signals
        # This is a simple aggregation (summing). More complex logic can be used,
        # such as voting, weighted averaging, or a meta-model.
        all_signals['final_signal'] = all_signals.sum(axis=1)

        # Normalize the final signal
        all_signals['final_signal'] = all_signals['final_signal'].clip(-1, 1).astype(int)

        logger.info("Signal aggregation complete.")
        return all_signals[['final_signal']]

    def run_for_multiple_assets(self, data_dict: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """
        Runs the signal generation process for multiple assets.

        Args:
            data_dict: A dictionary where keys are asset symbols and values are
                       their corresponding data DataFrames.

        Returns:
            A dictionary where keys are asset symbols and values are their
            resulting signal DataFrames.
        """
        logger.info(f"Running signal generation for {len(data_dict)} assets.")
        results = {}
        for symbol, data in data_dict.items():
            logger.debug(f"Processing asset: {symbol}")
            # In a real system, you would first apply feature engineering
            # data_featured = FeatureEngineer.add_technical_indicators(data)
            results[symbol] = self.generate_signals_for_asset(data)

        return results
