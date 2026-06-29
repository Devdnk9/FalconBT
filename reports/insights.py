"""
FalconBT Strategy Insights

Generates human-readable insights from a completed
backtest.

Responsibilities
----------------
- Identify strengths
- Identify weaknesses
- Generate recommendations

Does NOT
--------
- Export HTML
- Plot charts
- Calculate statistics
"""

from __future__ import annotations

from dataclasses import dataclass

from reports.statistics import Statistics
from reports.drawdown import Drawdown
from reports.analytics import Analytics
from reports.score import StrategyScore


@dataclass(slots=True)
class Insights:

    statistics: Statistics
    drawdown: Drawdown
    analytics: Analytics
    score: StrategyScore

    # ======================================================
    # Strengths
    # ======================================================

    @property
    def strengths(self) -> list[str]:

        strengths = []

        if self.statistics.profit_factor >= 2:
            strengths.append(
                "Excellent Profit Factor (>2.0)."
            )

        if self.statistics.win_rate >= 50:
            strengths.append(
                "Win rate above 50%."
            )

        if self.drawdown.maximum_drawdown_percent <= 5:
            strengths.append(
                "Very low maximum drawdown."
            )

        if self.statistics.expectancy > 250:
            strengths.append(
                "Positive trade expectancy."
            )

        if self.score.score >= 75:
            strengths.append(
                "Overall strategy quality is strong."
            )

        return strengths

    # ======================================================
    # Weaknesses
    # ======================================================

    @property
    def weaknesses(self) -> list[str]:

        weaknesses = []

        if self.statistics.average_r < 0.50:
            weaknesses.append(
                "Average R is relatively low."
            )

        if self.statistics.win_rate < 45:
            weaknesses.append(
                "Win rate is below desired level."
            )

        if self.drawdown.maximum_drawdown_percent > 10:
            weaknesses.append(
                "Drawdown exceeds 10%."
            )

        if self.statistics.profit_factor < 1.5:
            weaknesses.append(
                "Profit Factor could be improved."
            )

        return weaknesses

    # ======================================================
    # Recommendations
    # ======================================================

    @property
    def recommendations(self) -> list[str]:

        ideas = []

        if self.statistics.average_r < 0.50:

            ideas.append(
                "Test ATR trailing stop."
            )

            ideas.append(
                "Test partial profit booking."
            )

        if self.drawdown.maximum_drawdown_percent > 8:

            ideas.append(
                "Add a market regime filter."
            )

        if self.statistics.win_rate < 50:

            ideas.append(
                "Improve entry quality."
            )

        if len(ideas) == 0:

            ideas.append(
                "Continue forward testing."
            )

        return ideas

    # ======================================================
    # Best Sector
    # ======================================================

    @property
    def best_sector(self) -> str:

        return (
            self.analytics
            .sector_summary
            .iloc[0]["sector"]
        )

    # ======================================================
    # Best Market Cap
    # ======================================================

    @property
    def best_market_cap(self) -> str:

        return (
            self.analytics
            .marketcap_summary
            .iloc[0]["market_cap"]
        )

    # ======================================================
    # Summary
    # ======================================================

    def summary(self) -> str:

        text = []

        text.append("")
        text.append("=" * 60)
        text.append(" FalconBT Strategy Insights ")
        text.append("=" * 60)
        text.append("")

        text.append("Strengths")

        for item in self.strengths:
            text.append(f"  ✓ {item}")

        text.append("")
        text.append("Weaknesses")

        for item in self.weaknesses:
            text.append(f"  • {item}")

        text.append("")
        text.append("Recommendations")

        for item in self.recommendations:
            text.append(f"  → {item}")

        text.append("")
        text.append(
            f"Best Sector      : {self.best_sector}"
        )

        text.append(
            f"Best Market Cap  : {self.best_market_cap}"
        )

        text.append("")

        return "\n".join(text)