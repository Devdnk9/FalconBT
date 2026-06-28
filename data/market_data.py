"""
FalconBT MarketData

Container for all market data belonging to a single symbol.

Stores multiple timeframes and provides helper methods for
fast candle lookup.

Responsibilities
----------------
- Store intraday candles
- Store daily candles
- Fast timestamp lookup
- Previous-day calculations
- Latest candle lookup
"""

from __future__ import annotations

from bisect import bisect_left
from datetime import datetime, date
from typing import Optional

from data.candle import Candle


class MarketData:
    """
    Market data for a single symbol.
    """

    def __init__(self, symbol: str):

        self.symbol = symbol.upper()

        self.intraday: list[Candle] = []

        self.daily: list[Candle] = []

    # ==========================================================
    # Add Data
    # ==========================================================

    def set_intraday(
        self,
        candles: list[Candle],
    ) -> None:

        self.intraday = sorted(
            candles,
            key=lambda c: c.timestamp,
        )

    def set_daily(
        self,
        candles: list[Candle],
    ) -> None:

        self.daily = sorted(
            candles,
            key=lambda c: c.timestamp,
        )

    # ==========================================================
    # Status
    # ==========================================================

    def has_intraday(self) -> bool:

        return len(self.intraday) > 0

    def has_daily(self) -> bool:

        return len(self.daily) > 0

    # ==========================================================
    # Latest
    # ==========================================================

    def latest_intraday(self) -> Optional[Candle]:

        if not self.intraday:
            return None

        return self.intraday[-1]

    def latest_daily(self) -> Optional[Candle]:

        if not self.daily:
            return None

        return self.daily[-1]

    # ==========================================================
    # Lookup
    # ==========================================================

    def intraday_at(
        self,
        timestamp: datetime,
    ) -> Optional[Candle]:

        for candle in self.intraday:

            if candle.timestamp == timestamp:
                return candle

        return None

    # ==========================================================
    # Previous Day
    # ==========================================================

    def previous_day(
        self,
        current_time: datetime,
    ) -> Optional[Candle]:

        current_date = current_time.date()

        previous = None

        for candle in self.daily:

            if candle.timestamp.date() < current_date:
                previous = candle

            else:
                break

        return previous

    def previous_day_high(
        self,
        current_time: datetime,
    ) -> Optional[float]:

        candle = self.previous_day(current_time)

        if candle is None:
            return None

        return candle.high

    def previous_day_low(
        self,
        current_time: datetime,
    ) -> Optional[float]:

        candle = self.previous_day(current_time)

        if candle is None:
            return None

        return candle.low

    # ==========================================================
    # Utilities
    # ==========================================================

    def intraday_count(self) -> int:

        return len(self.intraday)

    def daily_count(self) -> int:

        return len(self.daily)

    def __len__(self) -> int:

        return len(self.intraday)

    def __repr__(self) -> str:

        return (
            f"MarketData("
            f"symbol='{self.symbol}', "
            f"intraday={len(self.intraday)}, "
            f"daily={len(self.daily)})"
        )