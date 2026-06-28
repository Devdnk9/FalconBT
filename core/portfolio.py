"""
FalconBT Portfolio

Maintains the current portfolio state during a backtest.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from config.backtest_config import BacktestConfig
from core.position import Position
from core.trade import Trade


@dataclass(slots=True)
class Portfolio:
    """
    Represents the entire trading portfolio.
    """

    config: BacktestConfig

    # ----------------------------------------------------------
    # Capital
    # ----------------------------------------------------------

    cash: float = field(init=False)

    deployed_capital: float = 0.0

    # ----------------------------------------------------------
    # Positions
    # ----------------------------------------------------------

    open_positions: dict[str, Position] = field(
        default_factory=dict
    )

    closed_trades: list[Trade] = field(
        default_factory=list
    )

    # ----------------------------------------------------------
    # Initialization
    # ----------------------------------------------------------

    def __post_init__(self):

        self.cash = self.config.initial_capital

    # ==========================================================
    # Position Management
    # ==========================================================

    def has_position(
        self,
        symbol: str,
    ) -> bool:

        return symbol in self.open_positions

    def add(
        self,
        position: Position,
    ) -> None:

        if self.has_position(position.symbol):
            raise ValueError(
                f"{position.symbol} already exists."
            )

        capital = (
            position.entry_price
            * position.quantity
        )

        if capital > self.cash:
            raise ValueError(
                f"Insufficient cash to open {position.symbol}."
            )

        self.cash -= capital

        self.deployed_capital += capital

        self.open_positions[position.symbol] = position

    def remove(
        self,
        symbol: str,
    ) -> Trade:

        if symbol not in self.open_positions:
            raise KeyError(symbol)

        position = self.open_positions.pop(symbol)

        trade = position.to_trade()

        # Return the capital originally deployed
        entry_capital = (
            trade.entry_price
            * trade.quantity
        )

        self.cash += entry_capital

        # Add realized PnL
        self.cash += trade.net_pnl

        # Reduce deployed capital
        self.deployed_capital -= entry_capital

        self.closed_trades.append(trade)

        return trade

    # ==========================================================
    # Statistics
    # ==========================================================

    @property
    def open_trade_count(self) -> int:

        return len(self.open_positions)

    @property
    def closed_trade_count(self) -> int:

        return len(self.closed_trades)

    @property
    def total_realized_pnl(self) -> float:

        return sum(
            trade.net_pnl
            for trade in self.closed_trades
        )

    @property
    def total_equity(self) -> float:

        return (
            self.cash
            + self.deployed_capital
        )

    def __repr__(self) -> str:

        return (
            "Portfolio("
            f"Cash={self.cash:,.2f}, "
            f"Equity={self.total_equity:,.2f}, "
            f"Open={self.open_trade_count}, "
            f"Closed={self.closed_trade_count}, "
            f"PnL={self.total_realized_pnl:,.2f})"
        )