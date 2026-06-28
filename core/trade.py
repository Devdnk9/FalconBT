"""
FalconBT Trade

Immutable representation of a completed trade.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from core.enums import TradeSide


@dataclass(slots=True, frozen=True)
class Trade:
    """
    Represents one completed trade.
    """

    # ---------------------------------------------------------
    # Instrument
    # ---------------------------------------------------------

    symbol: str
    side: TradeSide

    sector: str
    market_cap: str

    # ---------------------------------------------------------
    # Entry
    # ---------------------------------------------------------

    entry_time: datetime
    entry_price: float

    quantity: int

    # ---------------------------------------------------------
    # Exit
    # ---------------------------------------------------------

    exit_time: datetime
    exit_price: float

    exit_reason: str

    # ---------------------------------------------------------
    # Risk
    # ---------------------------------------------------------

    initial_stop: float

    trailing_stop: Optional[float]

    risk_per_share: float

    # ---------------------------------------------------------
    # Results
    # ---------------------------------------------------------

    gross_pnl: float

    net_pnl: float

    r_multiple: float

    # ---------------------------------------------------------
    # Strategy Metadata
    # ---------------------------------------------------------

    strategy_name: str

    signal_time: datetime

    # =========================================================
    # Convenience Properties
    # =========================================================

    @property
    def holding_period(self) -> timedelta:
        """
        Trade duration.
        """
        return self.exit_time - self.entry_time

    @property
    def is_winner(self) -> bool:
        return self.net_pnl > 0

    @property
    def is_loser(self) -> bool:
        return self.net_pnl < 0

    @property
    def return_percent(self) -> float:
        """
        Percentage return based on entry price.
        """

        if self.entry_price == 0:
            return 0.0

        if self.side == TradeSide.BUY:
            return (
                (self.exit_price - self.entry_price)
                / self.entry_price
            ) * 100

        return (
            (self.entry_price - self.exit_price)
            / self.entry_price
        ) * 100

    def __repr__(self) -> str:

        return (
            f"Trade("
            f"{self.symbol}, "
            f"{self.side.name}, "
            f"Entry={self.entry_price:.2f}, "
            f"Exit={self.exit_price:.2f}, "
            f"PnL={self.net_pnl:.2f})"
        )