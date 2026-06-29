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


    # ==========================================================
    # Partial Exit
    # ==========================================================

    partial_exit_quantity: int = 0

    partial_exit_price: float = 0.0

    partial_exit_time: datetime | None = None

    partial_pnl: float = 0.0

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
    def has_partial_exit(self) -> bool:
        """
        True if a partial exit occurred.
        """
        return self.partial_exit_quantity > 0

    @property
    def remaining_quantity(self) -> int:
        """
        Quantity exited at the final exit.
        """
        return self.quantity - self.partial_exit_quantity
    
    @property
    def exit_count(self) -> int:
        """
        Number of exit events.
        """
        return 2 if self.has_partial_exit else 1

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
            f"PnL={self.net_pnl:.2f}, "
            f"Partial={self.partial_exit_quantity}, "
            f"Exit={self.exit_reason})"
        )