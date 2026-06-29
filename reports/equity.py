"""
FalconBT Equity Timeline

Builds the portfolio equity timeline from completed trades.

Responsibilities
----------------
- Build equity timeline
- Track running equity
- Track equity peaks
- Calculate drawdown
- Provide analytics for reporting

Does NOT
--------
- Plot charts
- Export CSV
- Calculate trading statistics
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from core.trade import Trade


@dataclass(slots=True)
class Equity:
    """
    Builds the portfolio equity timeline.
    """

    trades: list[Trade]
    initial_capital: float

    _dataframe: pd.DataFrame = field(
        init=False,
        repr=False,
    )

    # ==========================================================
    # Initialization
    # ==========================================================

    def __post_init__(self) -> None:
        """
        Validate inputs and build the timeline once.
        """

        if self.initial_capital <= 0:
            raise ValueError(
                "Initial capital must be greater than zero."
            )

        self._dataframe = self._build_timeline()

        if self._dataframe.empty:
            raise RuntimeError(
                "Equity timeline could not be created."
            )

    # ==========================================================
    # Timeline Builder
    # ==========================================================

    def _build_timeline(self) -> pd.DataFrame:
        """
        Build the complete equity timeline.
        """

        rows: list[dict[str, Any]] = []

        equity = self.initial_capital
        peak = equity

        rows.append(
            {
                "trade_number": 0,
                "symbol": "",
                "exit_time": None,
                "pnl": 0.0,
                "equity": equity,
                "peak": peak,
                "drawdown": 0.0,
                "drawdown_pct": 0.0,
            }
        )

        sorted_trades = sorted(
            self.trades,
            key=lambda trade: trade.exit_time,
        )

        for trade_number, trade in enumerate(
            sorted_trades,
            start=1,
        ):

            equity += trade.net_pnl

            peak = max(
                peak,
                equity,
            )

            drawdown = peak - equity

            drawdown_pct = (
                0.0
                if peak == 0
                else (drawdown / peak) * 100
            )

            rows.append(
                {
                    "trade_number": trade_number,
                    "symbol": trade.symbol,
                    "exit_time": trade.exit_time,
                    "pnl": trade.net_pnl,
                    "equity": equity,
                    "peak": peak,
                    "drawdown": drawdown,
                    "drawdown_pct": drawdown_pct,
                }
            )

        return pd.DataFrame(rows)

    # ==========================================================
    # Data Access
    # ==========================================================

    @property
    def dataframe(self) -> pd.DataFrame:
        """
        Cached equity dataframe.
        """

        return self._dataframe

    @property
    def trade_count(self) -> int:
        """
        Number of completed trades.
        """

        return len(self.trades)

    # ==========================================================
    # Equity Metrics
    # ==========================================================

    @property
    def final_equity(self) -> float:

        return float(
            self._dataframe.iloc[-1]["equity"]
        )

    @property
    def maximum_equity(self) -> float:

        return float(
            self._dataframe["equity"].max()
        )

    @property
    def minimum_equity(self) -> float:

        return float(
            self._dataframe["equity"].min()
        )

    # ==========================================================
    # Drawdown Metrics
    # ==========================================================

    @property
    def maximum_drawdown(self) -> float:

        return float(
            self._dataframe["drawdown"].max()
        )

    @property
    def maximum_drawdown_percent(self) -> float:

        return float(
            self._dataframe["drawdown_pct"].max()
        )

    # ==========================================================
    # Summary
    # ==========================================================

    def summary(self) -> str:

        return f"""
================ FalconBT Equity ================

Trades               : {self.trade_count:,}

Initial Capital      : {self.initial_capital:,.2f}

Final Equity         : {self.final_equity:,.2f}

Highest Equity       : {self.maximum_equity:,.2f}

Lowest Equity        : {self.minimum_equity:,.2f}

Maximum Drawdown     : {self.maximum_drawdown:,.2f}

Maximum Drawdown %   : {self.maximum_drawdown_percent:.2f}%

=================================================
"""