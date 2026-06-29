"""
FalconBT Position

Represents one active (or waiting) position.

A Position manages:

- Entry
- Stops
- PnL
- Lifecycle

It eventually becomes a completed Trade.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from core.enums import PositionStatus, TradeSide
from core.signal import Signal
from core.trade import Trade


@dataclass(slots=True)
class Position:
    """
    One live trading position.
    """

    # ==========================================================
    # Signal
    # ==========================================================

    signal: Signal

    # ==========================================================
    # Entry
    # ==========================================================

    quantity: int

    entry_price: float = 0.0

    entry_time: Optional[datetime] = None

    # ==========================================================
    # Stop Loss
    # ==========================================================

    initial_stop: float = 0.0

    current_stop: float = 0.0

    trailing_percent: float = 3.0

    # ==========================================================
    # State
    # ==========================================================

    status: PositionStatus = PositionStatus.WAITING

    current_price: float = 0.0

    lowest_price: float = 0.0

    highest_price: float = 0.0

    # ==========================================================
    # Exit
    # ==========================================================

    exit_price: float = 0.0

    exit_time: Optional[datetime] = None

    exit_reason: str = ""

    # ==========================================================
    # Partial Exit
    # ==========================================================

    remaining_quantity: int = 0

    partial_exit_done: bool = False

    break_even_active: bool = False

    partial_exit_quantity: int = 0

    partial_exit_price: float = 0.0

    partial_exit_time: datetime | None = None

    partial_pnl: float = 0.0    


    # ==========================================================
    # Properties
    # ==========================================================

    @property
    def symbol(self) -> str:
        return self.signal.symbol

    @property
    def side(self) -> TradeSide:
        return self.signal.side

    @property
    def is_waiting(self) -> bool:
        return self.status == PositionStatus.WAITING

    @property
    def is_open(self) -> bool:
        return self.status == PositionStatus.OPEN

    @property
    def is_closed(self) -> bool:
        return self.status == PositionStatus.CLOSED

    @property
    def has_open_quantity(self) -> bool:
        """
        Returns True while any shares/contracts remain open.
        """
        return self.remaining_quantity > 0
    
    @property
    def risk_per_share(self) -> float:
        """
        Distance between entry and initial stop.
        """

        if self.entry_price == 0:
            return 0.0

        return abs(
            self.initial_stop - self.entry_price
        )

    @property
    def unrealized_pnl(self) -> float:
        """
        Current PnL.

        Short strategy.
        """

        if not self.is_open:
            return 0.0

        return (
            self.entry_price
            - self.current_price
        ) * self.remaining_quantity

    @property
    def realized_pnl(self) -> float:
        """
        PnL after closing.
        """

        if not self.is_closed:
            return 0.0

        final_pnl = (
            self.entry_price
            - self.exit_price
        ) * self.remaining_quantity

        return self.partial_pnl + final_pnl

    def __repr__(self) -> str:

        return (
            f"Position("
            f"{self.symbol}, "
            f"{self.status.name}, "
            f"Entry={self.entry_price:.2f}, "
            f"Current={self.current_price:.2f}, "
            f"PnL={self.unrealized_pnl:.2f})"
        )
    
    # ==========================================================
    # Position Entry
    # ==========================================================

    def enter(
        self,
        entry_price: float,
        entry_time: datetime,
        quantity: int,
        initial_stop: float,
    ) -> None:
        """
        Enter the position.

        Parameters
        ----------
        entry_price
            Executed entry price (next candle open)

        entry_time
            Entry timestamp

        quantity
            Position size

        initial_stop
            Previous day's high
        """

        if self.status != PositionStatus.WAITING:
            raise RuntimeError(
                "Position has already been entered."
            )

        self.entry_price = entry_price
        self.entry_time = entry_time
        self.quantity = quantity
        

        self.initial_stop = initial_stop
        self.current_stop = initial_stop

        self.current_price = entry_price
        self.lowest_price = entry_price
        self.highest_price = entry_price

        self.status = PositionStatus.OPEN
        self.remaining_quantity = quantity

    # ==========================================================
    # Update
    # ==========================================================

    def update_price(
        self,
        price: float,
    ) -> None:
        """
        Update current market price.
        """

        if not self.is_open:
            return

        self.current_price = price

        # Short strategy:
        # Lowest price reached since entry

        if (
            self.lowest_price == 0
            or price < self.lowest_price
        ):
            self.lowest_price = price

    # ==========================================================
    # Trailing Stop
    # ==========================================================

    def update_trailing_stop(self) -> None:
        """
        Update trailing stop for SHORT trades.

        Stop = Lowest Price × (1 + trailing %)
        """

        if not self.is_open:
            return

        new_stop = (
            self.lowest_price
            * (1 + self.trailing_percent / 100)
        )

        # Never widen stop

        if new_stop < self.current_stop:
            self.current_stop = new_stop
    
    def process_candle(
        self,
        candle,
    ) -> bool:
        """
        Process one completed OHLC candle.

        Returns
        -------
        bool
            True if the position is closed.
        """

        if not self.is_open:
            return False

        # ---------------------------------------------------------
        # Update latest traded price
        # ---------------------------------------------------------

        self.current_price = candle.close

        # ---------------------------------------------------------
        # Lowest price reached
        # ---------------------------------------------------------

        if candle.low < self.lowest_price:
            self.lowest_price = candle.low

        # ---------------------------------------------------------
        # Trailing stop
        # ---------------------------------------------------------

        self.update_trailing_stop()

        # ---------------------------------------------------------
        # Debug
        # ---------------------------------------------------------

        print(
            f"{candle.timestamp}"
            f" | O={candle.open:.2f}"
            f" H={candle.high:.2f}"
            f" L={candle.low:.2f}"
            f" C={candle.close:.2f}"
            f" | Stop={self.current_stop:.2f}"
        )

        # ---------------------------------------------------------
        # Stop hit?
        # ---------------------------------------------------------

        if candle.high >= self.current_stop:

            self.close(
                exit_price=self.current_stop,
                exit_time=candle.timestamp,
                reason="Trailing Stop",
            )

            return True

        return False

    # ==========================================================
    # Exit Check
    # ==========================================================

    def should_exit(self) -> bool:
        """
        Returns True if stop-loss has been hit.
        """

        if not self.is_open:
            return False

        return self.current_price >= self.current_stop
    
    
    def book_partial(
        self,
        quantity: int,
        price: float,
        timestamp: datetime,
    ) -> None:
        """
        Books a partial exit.
        """

        if quantity <= 0:
            raise ValueError(
                "Partial quantity must be greater than zero."
            )

        if quantity > self.remaining_quantity:
            raise ValueError(
                "Partial quantity exceeds remaining quantity."
            )

        pnl = (
            self.entry_price - price
        ) * quantity

        self.partial_pnl += pnl

        self.partial_exit_done = True

        self.break_even_active = True

        self.partial_exit_quantity += quantity

        self.current_stop = self.entry_price

        self.partial_exit_price = price

        self.partial_exit_time = timestamp

        self.remaining_quantity -= quantity

        # if self.remaining_quantity == 0:
        #     self.status = PositionStatus.CLOSED

        print(
            f"PARTIAL EXIT "
            f"{quantity} @ {price:.2f}"
        )




    # ==========================================================
    # Close Position
    # ==========================================================

    def close(
        self,
        exit_price: float,
        exit_time: datetime,
        reason: str,
    ) -> None:
        """
        Close the position.
        """

        if not self.is_open:
            raise RuntimeError(
                "Cannot close a position that is not OPEN."
            )

        self.exit_price = exit_price
        self.exit_time = exit_time
        self.exit_reason = reason

        self.current_price = exit_price

        self.status = PositionStatus.CLOSED

        # ---------------------------------------------------------
        # Debug
        # ---------------------------------------------------------

        print()
        print("=" * 60)
        print("POSITION CLOSED")
        print("=" * 60)
        print(f"Symbol      : {self.symbol}")
        print(f"Entry Price : {self.entry_price:.2f}")
        print(f"Exit Price  : {self.exit_price:.2f}")
        print(f"Original Qty : {self.quantity}")
        print(f"Remaining Qty: {self.remaining_quantity}")
        print(f"Partial Qty  : {self.partial_exit_quantity}")
        print(f"PnL         : {self.realized_pnl:.2f}")
        print(f"Reason      : {reason}")
        print("=" * 60)
        print()

    # ==========================================================
    # Trade Conversion
    # ==========================================================

    def to_trade(
        self,
        strategy_name: str = "FalconBT",
    ) -> Trade:
        """
        Convert the closed position into an immutable Trade.
        """

        if not self.is_closed:
            raise RuntimeError(
                "Position must be CLOSED before converting to Trade."
            )

        risk = self.risk_per_share * self.quantity

        if risk == 0:
            r_multiple = 0.0
        else:
            r_multiple = self.realized_pnl / risk

        return Trade(
            symbol=self.signal.symbol,
            side=self.signal.side,
            sector=self.signal.sector,
            market_cap=self.signal.market_cap,

            entry_time=self.entry_time,
            entry_price=self.entry_price,

            quantity=self.quantity,

            exit_time=self.exit_time,
            exit_price=self.exit_price,
            exit_reason=self.exit_reason,

            initial_stop=self.initial_stop,
            trailing_stop=self.current_stop,

            risk_per_share=self.risk_per_share,
            partial_exit_quantity=self.partial_exit_quantity,

            partial_exit_price=self.partial_exit_price,

            partial_exit_time=self.partial_exit_time,

            partial_pnl=self.partial_pnl,

            gross_pnl=self.realized_pnl,
            net_pnl=self.realized_pnl,

            r_multiple=r_multiple,

            strategy_name=strategy_name,

            signal_time=self.signal.signal_time,
        )