"""
FalconBT Backtest Configuration

Central configuration for the entire backtesting engine.

Every major component should receive ONE instance of this class.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from engine.exit.base_exit import BaseExit
from engine.exit.partial_profit_exit import PartialProfitExit

@dataclass(slots=True)
class BacktestConfig:
    """
    Global backtest configuration.
    """
    # ==========================================================
    # Portfolio
    # ==========================================================

    initial_capital: float = 1_000_000

    max_open_positions: int = 20

    max_portfolio_risk_percent: float = 5.0

    # ==========================================================
    # Position Sizing
    # ==========================================================

    risk_per_trade: float = 2_000
    
    # ==========================================================
    # Exit Strategy
    # ==========================================================

  
    exit_strategy: BaseExit = field(
        default_factory=PartialProfitExit
    )

    # ==========================================================
    # Partial Profit
    # ==========================================================

    partial_profit_percent: float = 3.0

    partial_quantity_percent: int = 50

    final_target_percent: float = 5.0

    move_stop_to_entry: bool = True
    # ==========================================================
    # Stops
    # ==========================================================

    trailing_stop_percent: float = 3.0

    # ==========================================================
    # Execution
    # ==========================================================

    enter_next_candle: bool = True

    # ==========================================================
    # Trading Costs
    # ==========================================================

    commission_percent: float = 0.0

    slippage_percent: float = 0.0

    # ==========================================================
    # Backtest
    # ==========================================================

    allow_same_day_reentry: bool = False

    use_cache: bool = True

    # ==========================================================
    # Reporting
    # ==========================================================

    export_trades: bool = True

    export_equity_curve: bool = True

    export_monthly_returns: bool = True

    # ==========================================================
    # Validation
    # ==========================================================

    def __post_init__(self) -> None:

        if self.initial_capital <= 0:
            raise ValueError(
                "Initial capital must be greater than zero."
            )

        if self.risk_per_trade <= 0:
            raise ValueError(
                "Risk per trade must be greater than zero."
            )

        if self.trailing_stop_percent <= 0:
            raise ValueError(
                "Trailing stop must be greater than zero."
            )

        if self.max_open_positions <= 0:
            raise ValueError(
                "Maximum open positions must be greater than zero."
            )

        if not (
            0
            < self.max_portfolio_risk_percent
            <= 100
        ):
            raise ValueError(
                "Portfolio risk must be between 0 and 100."
            )
        if self.partial_profit_percent <= 0:
            raise ValueError(
                "Partial profit percent must be greater than zero."
            )

        if self.final_target_percent <= self.partial_profit_percent:
            raise ValueError(
                "Final target must be greater than partial target."
            )

        if not (0 < self.partial_quantity_percent <= 100):
            raise ValueError(
                "Partial quantity must be between 1 and 100."
            )
