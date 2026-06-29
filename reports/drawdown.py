"""
FalconBT Drawdown Analytics

Analyzes portfolio drawdowns using the equity timeline.

Responsibilities
----------------
- Maximum drawdown
- Drawdown periods
- Recovery periods
- Longest drawdown
- Average drawdown

Does NOT
--------
- Build equity
- Plot charts
- Export CSV
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from reports.equity import Equity


@dataclass(slots=True)
class Drawdown:
    """
    Analyze drawdowns from the equity timeline.
    """

    equity: Equity

    # ==========================================================
    # Data
    # ==========================================================

    @property
    def dataframe(self) -> pd.DataFrame:

        return self.equity.dataframe

    # ==========================================================
    # Metrics
    # ==========================================================

    @property
    def maximum_drawdown(self) -> float:

        return float(
            self.dataframe["drawdown"].max()
        )

    @property
    def maximum_drawdown_percent(self) -> float:

        return float(
            self.dataframe["drawdown_pct"].max()
        )

    @property
    def average_drawdown(self) -> float:

        active = self.dataframe[
            self.dataframe["drawdown"] > 0
        ]

        if active.empty:
            return 0.0

        return float(
            active["drawdown"].mean()
        )

    @property
    def average_drawdown_percent(self) -> float:

        active = self.dataframe[
            self.dataframe["drawdown_pct"] > 0
        ]

        if active.empty:
            return 0.0

        return float(
            active["drawdown_pct"].mean()
        )

    @property
    def longest_drawdown(self) -> int:
        """
        Longest consecutive underwater trades.
        """

        longest = 0
        current = 0

        for value in self.dataframe["drawdown"]:

            if value > 0:
                current += 1
                longest = max(
                    longest,
                    current,
                )
            else:
                current = 0

        return longest

    @property
    def drawdown_periods(self) -> int:
        """
        Number of independent drawdown events.
        """

        periods = 0
        active = False

        for value in self.dataframe["drawdown"]:

            if value > 0:

                if not active:
                    periods += 1
                    active = True

            else:
                active = False

        return periods

    # ==========================================================
    # Summary
    # ==========================================================

    def summary(self) -> str:

        return f"""
================ FalconBT Drawdown ================

Maximum Drawdown        : {self.maximum_drawdown:,.2f}

Maximum Drawdown %      : {self.maximum_drawdown_percent:.2f}%

Average Drawdown        : {self.average_drawdown:,.2f}

Average Drawdown %      : {self.average_drawdown_percent:.2f}%

Longest Drawdown        : {self.longest_drawdown} trades

Drawdown Periods        : {self.drawdown_periods}

===================================================
"""