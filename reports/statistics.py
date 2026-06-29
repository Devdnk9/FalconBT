"""
FalconBT Statistics

Calculates performance metrics from completed trades.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean

from core.trade import Trade


@dataclass(slots=True)
class Statistics:
    """
    Calculates portfolio statistics.
    """

    trades: list[Trade]

    # ==========================================================
    # Basic Counts
    # ==========================================================

    @property
    def total_trades(self) -> int:
        return len(self.trades)

    @property
    def winning_trades(self) -> int:
        return sum(
            1
            for trade in self.trades
            if trade.net_pnl > 0
        )

    @property
    def losing_trades(self) -> int:
        return sum(
            1
            for trade in self.trades
            if trade.net_pnl < 0
        )

    @property
    def breakeven_trades(self) -> int:
        return sum(
            1
            for trade in self.trades
            if trade.net_pnl == 0
        )

    # ==========================================================
    # Win Rate
    # ==========================================================

    @property
    def win_rate(self) -> float:

        if self.total_trades == 0:
            return 0.0

        return (
            self.winning_trades
            / self.total_trades
        ) * 100

    # ==========================================================
    # Profit / Loss
    # ==========================================================

    @property
    def gross_profit(self) -> float:

        return sum(
            trade.net_pnl
            for trade in self.trades
            if trade.net_pnl > 0
        )

    @property
    def gross_loss(self) -> float:

        return abs(
            sum(
                trade.net_pnl
                for trade in self.trades
                if trade.net_pnl < 0
            )
        )

    @property
    def net_profit(self) -> float:

        return sum(
            trade.net_pnl
            for trade in self.trades
        )

    # ==========================================================
    # Average Trade
    # ==========================================================

    @property
    def average_trade(self) -> float:

        if self.total_trades == 0:
            return 0.0

        return self.net_profit / self.total_trades

    @property
    def average_winner(self) -> float:

        winners = [
            trade.net_pnl
            for trade in self.trades
            if trade.net_pnl > 0
        ]

        return mean(winners) if winners else 0.0

    @property
    def average_loser(self) -> float:

        losers = [
            abs(trade.net_pnl)
            for trade in self.trades
            if trade.net_pnl < 0
        ]

        return mean(losers) if losers else 0.0

    # ==========================================================
    # Extremes
    # ==========================================================

    @property
    def largest_winner(self) -> float:

        winners = [
            trade.net_pnl
            for trade in self.trades
            if trade.net_pnl > 0
        ]

        return max(winners) if winners else 0.0

    @property
    def largest_loser(self) -> float:

        losers = [
            trade.net_pnl
            for trade in self.trades
            if trade.net_pnl < 0
        ]

        return min(losers) if losers else 0.0

    # ==========================================================
    # Risk
    # ==========================================================

    @property
    def average_r(self) -> float:

        if self.total_trades == 0:
            return 0.0

        return mean(
            trade.r_multiple
            for trade in self.trades
        )

    @property
    def profit_factor(self) -> float:

        if self.gross_loss == 0:
            return 0.0

        return self.gross_profit / self.gross_loss

    @property
    def expectancy(self) -> float:

        return self.average_trade

    # ==========================================================
    # Holding Period
    # ==========================================================

    @property
    def average_hold_hours(self) -> float:

        hours = []

        for trade in self.trades:

            if (
                trade.entry_time is None
                or trade.exit_time is None
            ):
                continue

            duration = (
                trade.exit_time
                - trade.entry_time
            )

            hours.append(
                duration.total_seconds() / 3600
            )

        return mean(hours) if hours else 0.0

    @property
    def target1_hit_rate(self) -> float:

        if not self.trades:
            return 0.0

        hits = sum(
            trade.has_partial_exit
            for trade in self.trades
        )

        return hits / len(self.trades) * 100
    
    @property
    def target2_hit_rate(self) -> float:

        target2 = sum(
            trade.exit_reason == "Target 2"
            for trade in self.trades
        )

        if not self.trades:
            return 0.0

        return target2 / len(self.trades) * 100
    
    @property
    def breakeven_rate(self) -> float:

        breakeven = sum(
            trade.exit_reason == "Break Even"
            for trade in self.trades
        )

        if not self.trades:
            return 0.0

        return breakeven / len(self.trades) * 100
    
    @property
    def average_partial_profit(self) -> float:

        partials = [
            trade.partial_pnl
            for trade in self.trades
            if trade.has_partial_exit
        ]

        if not partials:
            return 0.0

        return sum(partials) / len(partials)

    # ==========================================================
    # Printing
    # ==========================================================

    def summary(self) -> str:

        return f"""
================ FalconBT Statistics ================

Trades           : {self.total_trades}

Wins             : {self.winning_trades}

Losses           : {self.losing_trades}

Breakeven        : {self.breakeven_trades}

Win Rate         : {self.win_rate:.2f}%

Gross Profit     : {self.gross_profit:,.2f}

Gross Loss       : {self.gross_loss:,.2f}

Net Profit       : {self.net_profit:,.2f}

Average Winner   : {self.average_winner:,.2f}

Average Loser    : {self.average_loser:,.2f}

Profit Factor    : {self.profit_factor:.2f}

Average R        : {self.average_r:.2f}

Expectancy       : {self.expectancy:,.2f}

Target 1 Hit %     : {self.target1_hit_rate:.2f}%

Target 2 Hit %     : {self.target2_hit_rate:.2f}%

Break Even %       : {self.breakeven_rate:.2f}%

Average Partial    : {self.average_partial_profit:,.2f}

Avg Hold (Hours) : {self.average_hold_hours:.2f}

=====================================================
"""