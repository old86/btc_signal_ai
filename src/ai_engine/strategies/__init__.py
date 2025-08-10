"""
Strategies Package.

This package contains implementations of various trading strategies.
Each strategy should inherit from the `BaseStrategy` class.
"""
# This file makes the 'strategies' directory a Python package.

from .base_strategy import BaseStrategy
from .trend_following import MovingAverageCrossover
from .mean_reversion import BollingerBandsMeanReversion
from .breakout_strategy import DonchianChannelBreakout
from .volatility_scalping import VolatilityScalping

# A registry to easily access all available strategy classes
STRATEGY_REGISTRY = {
    MovingAverageCrossover.name: MovingAverageCrossover,
    BollingerBandsMeanReversion.name: BollingerBandsMeanReversion,
    DonchianChannelBreakout.name: DonchianChannelBreakout,
    VolatilityScalping.name: VolatilityScalping,
}
