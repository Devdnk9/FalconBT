"""
FalconBT Candle

Immutable representation of a market candle.

Every market data provider (Yahoo, Broker, CSV)
must produce Candle objects.

The backtesting engine never works directly
with pandas DataFrames.
"""

# ============================================================
# Standard Library
# ============================================================

from dataclasses import dataclass
from datetime import datetime

# ============================================================
# Local Imports
# ============================================================

from core.enums import (
    DataInterval,
    Market,
    DataProvider,
)


@dataclass(slots=True, frozen=True)
class Candle:
    """
    Immutable OHLCV candle.
    """

    symbol: str

    timestamp: datetime

    open: float

    high: float

    low: float

    close: float

    volume: float

    interval: DataInterval

    market: Market

    provider: DataProvider

    @property
    def typical_price(self) -> float:
        """
        Typical Price
        """

        return (
            self.high +
            self.low +
            self.close
        ) / 3

    @property
    def hl2(self) -> float:
        """
        HL2
        """

        return (
            self.high +
            self.low
        ) / 2

    @property
    def ohlc4(self) -> float:
        """
        OHLC4
        """

        return (
            self.open +
            self.high +
            self.low +
            self.close
        ) / 4

    @property
    def body(self) -> float:
        """
        Candle body.
        """

        return abs(
            self.close -
            self.open
        )

    @property
    def range(self) -> float:
        """
        High - Low
        """

        return (
            self.high -
            self.low
        )

    @property
    def is_green(self) -> bool:
        """
        Bullish candle.
        """

        return self.close > self.open

    @property
    def is_red(self) -> bool:
        """
        Bearish candle.
        """

        return self.close < self.open

    @property
    def upper_wick(self) -> float:
        """
        Upper shadow.
        """

        return self.high - max(
            self.open,
            self.close,
        )

    @property
    def lower_wick(self) -> float:
        """
        Lower shadow.
        """

        return min(
            self.open,
            self.close,
        ) - self.low

    def __str__(self) -> str:

        return (
            f"{self.timestamp} | "
            f"{self.symbol} | "
            f"O:{self.open:.2f} "
            f"H:{self.high:.2f} "
            f"L:{self.low:.2f} "
            f"C:{self.close:.2f}"
        )