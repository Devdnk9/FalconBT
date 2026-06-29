"""
FalconBT Engine Audit

Validates the integrity of completed backtests.
"""

from __future__ import annotations

from dataclasses import dataclass

from core.portfolio import Portfolio
from core.trade import Trade


@dataclass(slots=True)
class Audit:
    """
    Performs integrity checks on a completed backtest.
    """

    portfolio: Portfolio

    # ==========================================================
    # Duplicate Trades
    # ==========================================================

    @property
    def duplicate_trades(self) -> int:

        seen = set()
        duplicates = 0

        for trade in self.portfolio.closed_trades:

            key = (
                trade.symbol,
                trade.entry_time,
                trade.side,
            )

            if key in seen:
                duplicates += 1
            else:
                seen.add(key)

        return duplicates

    # ==========================================================
    # Invalid Quantity
    # ==========================================================

    @property
    def invalid_quantity(self) -> int:

        return sum(
            1
            for trade in self.portfolio.closed_trades
            if trade.quantity <= 0
        )

    # ==========================================================
    # Invalid Prices
    # ==========================================================

    @property
    def invalid_prices(self) -> int:

        count = 0

        for trade in self.portfolio.closed_trades:

            if (
                trade.entry_price <= 0
                or trade.exit_price <= 0
                or trade.initial_stop <= 0
            ):
                count += 1

        return count

    # ==========================================================
    # Invalid Time
    # ==========================================================

    @property
    def invalid_time(self) -> int:

        count = 0

        for trade in self.portfolio.closed_trades:

            if (
                trade.entry_time is None
                or trade.exit_time is None
            ):
                count += 1
                continue

            if trade.entry_time > trade.exit_time:
                count += 1

        return count

    # ==========================================================
    # Portfolio Check
    # ==========================================================

    @property
    def portfolio_balanced(self) -> bool:

        realized = sum(
            trade.net_pnl
            for trade in self.portfolio.closed_trades
        )

        return abs(
            realized
            - self.portfolio.total_realized_pnl
        ) < 0.01

    # ==========================================================
    # Open Positions
    # ==========================================================

    @property
    def open_positions(self) -> int:

        return self.portfolio.open_trade_count

    # ==========================================================
    # Overall Status
    # ==========================================================

    @property
    def passed(self) -> bool:

        return all([
            self.duplicate_trades == 0,
            self.invalid_quantity == 0,
            self.invalid_prices == 0,
            self.invalid_time == 0,
            self.portfolio_balanced,
            self.open_positions == 0,
        ])

    # ==========================================================
    # Summary
    # ==========================================================

    def summary(self) -> str:

        def status(ok: bool) -> str:
            return "PASS" if ok else "FAIL"

        return f"""
================ FalconBT Engine Audit ================

Trades              : {len(self.portfolio.closed_trades)}

Duplicate Trades    : {status(self.duplicate_trades == 0)}

Invalid Quantity    : {status(self.invalid_quantity == 0)}

Invalid Prices      : {status(self.invalid_prices == 0)}

Invalid Time        : {status(self.invalid_time == 0)}

Portfolio Balanced  : {status(self.portfolio_balanced)}

Open Positions      : {status(self.open_positions == 0)}

-------------------------------------------------------

Overall             : {status(self.passed)}

=======================================================
"""