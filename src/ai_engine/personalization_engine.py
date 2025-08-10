"""
Personalization Engine Module.

This module adapts the behavior of the AI engine based on individual
user profiles, such as risk tolerance and preferred strategies.
"""
from typing import Dict, Any, List

from src.app_core.logger import logger
from src.app_core.user_profile_manager import UserProfile, RiskAppetite
from src.ai_engine.signal_generator import SignalGenerator

class PersonalizationEngine:
    """
    Tailors AI engine components based on a user's profile.
    """
    def __init__(self, user_profile: UserProfile):
        """
        Initializes the PersonalizationEngine for a specific user.

        Args:
            user_profile: The UserProfile object for the user.
        """
        if not user_profile:
            raise ValueError("A valid UserProfile must be provided.")
        self.profile = user_profile
        logger.info(f"PersonalizationEngine initialized for user: {self.profile.username}")

    def get_personalized_strategies(self) -> List[Dict[str, Any]]:
        """
        Selects a list of strategies and parameters based on user preferences.

        Returns:
            A list of strategy configurations suitable for the SignalGenerator.
        """
        logger.debug(f"Getting personalized strategies for risk appetite: {self.profile.risk_appetite.value}")

        # Base strategy configurations
        strategies = {
            "crossover": {"name": "MovingAverageCrossover", "params": {"short_window": 20, "long_window": 50, "price_column": "close"}},
            "bollinger": {"name": "BollingerBandsMeanReversion", "params": {"window": 20, "std_dev": 2, "price_column": "close"}},
            "breakout": {"name": "DonchianChannelBreakout", "params": {"window": 20, "price_column_high": "high", "price_column_low": "low", "price_column_close": "close"}},
        }

        # --- Example Personalization Logic ---
        if self.profile.risk_appetite == RiskAppetite.CONSERVATIVE:
            # Conservative users might prefer longer-term, less frequent signals.
            strategies["crossover"]["params"]["short_window"] = 50
            strategies["crossover"]["params"]["long_window"] = 200
            # They might avoid more aggressive strategies like breakouts.
            return [strategies["crossover"]]

        elif self.profile.risk_appetite == RiskAppetite.MODERATE:
            # A balanced portfolio of strategies.
            return [strategies["crossover"], strategies["bollinger"]]

        elif self.profile.risk_appetite == RiskAppetite.AGGRESSIVE:
            # Aggressive users might prefer shorter-term signals and breakout strategies.
            strategies["crossover"]["params"]["short_window"] = 10
            strategies["crossover"]["params"]["long_window"] = 30
            return [strategies["crossover"], strategies["breakout"]]

        # Fallback to default if no risk appetite is set
        return [strategies["crossover"]]

    def get_personalized_risk_params(self) -> Dict[str, Any]:
        """
        Adjusts risk management parameters based on user's risk appetite.

        Returns:
            A dictionary of parameters for the RiskManager.
        """
        logger.debug(f"Getting personalized risk parameters for risk appetite: {self.profile.risk_appetite.value}")

        if self.profile.risk_appetite == RiskAppetite.CONSERVATIVE:
            return {"max_risk_per_trade_percent": 0.005, "max_drawdown_percent": 0.10}
        elif self.profile.risk_appetite == RiskAppetite.MODERATE:
            return {"max_risk_per_trade_percent": 0.01, "max_drawdown_percent": 0.15}
        elif self.profile.risk_appetite == RiskAppetite.AGGRESSIVE:
            return {"max_risk_per_trade_percent": 0.02, "max_drawdown_percent": 0.20}

        return {"max_risk_per_trade_percent": 0.01, "max_drawdown_percent": 0.15}

    def create_personalized_signal_generator(self) -> SignalGenerator:
        """
        Factory method to create a SignalGenerator with personalized strategies.
        """
        personalized_strategies = self.get_personalized_strategies()
        return SignalGenerator(active_strategies=personalized_strategies)
