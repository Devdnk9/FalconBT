"""
FalconBT Risk Manager

Responsible for all portfolio and position risk calculations.
"""

from __future__ import annotations

from dataclasses import dataclass

from config.backtest_config import BacktestConfig
from core.position import Position


@dataclass(slots=True)
class RiskManager:
    """
    Handles position sizing and portfolio risk.
    """

    config: BacktestConfig

    # ==========================================================
    # Position Size
    # ==========================================================

    def calculate_quantity(
        self,
        entry_price: float,
        stop_price: float,
    ) -> int:
        """
        Calculate quantity using fixed rupee risk.
        """

        risk_per_share = abs(stop_price - entry_price)

        if risk_per_share <= 0:
            return 0

        quantity = int(
            self.config.risk_per_trade / risk_per_share
        )

        return max(quantity, 0)

    # ==========================================================
    # Capital Required
    # ==========================================================

    def capital_required(
        self,
        entry_price: float,
        quantity: int,
    ) -> float:

        return entry_price * quantity

    # ==========================================================
    # Position Risk
    # ==========================================================

    def position_risk(
        self,
        position: Position,
    ) -> float:

        return (
            position.risk_per_share
            * position.quantity
        )

    # ==========================================================
    # Portfolio Risk
    # ==========================================================

    def portfolio_risk(
        self,
        positions: list[Position],
    ) -> float:

        return sum(
            self.position_risk(position)
            for position in positions
            if position.is_open
        )

    # ==========================================================
    # Remaining Portfolio Risk
    # ==========================================================

    def remaining_risk(
        self,
        positions: list[Position],
    ) -> float:

        max_risk = (
            self.config.initial_capital
            * self.config.max_portfolio_risk_percent
            / 100
        )

        return (
            max_risk
            - self.portfolio_risk(positions)
        )

    # ==========================================================
    # Validate Position
    # ==========================================================

    def can_open_position(
        self,
        positions: list[Position],
        new_position: Position,
    ) -> bool:

        open_positions = sum(
            1
            for position in positions
            if position.is_open
        )

        if (
            open_positions
            >= self.config.max_open_positions
        ):
            return False

        if (
            self.position_risk(new_position)
            > self.remaining_risk(positions)
        ):
            return False

        return True