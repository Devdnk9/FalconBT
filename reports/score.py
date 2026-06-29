"""
FalconBT Strategy Score

Assigns an overall strategy quality score.

Responsibilities
----------------
- Calculate score (0-100)
- Generate rating
- Generate health message

Does NOT
--------
- Print reports
- Export HTML
- Plot charts
"""

from __future__ import annotations

from dataclasses import dataclass

from reports.statistics import Statistics
from reports.drawdown import Drawdown


@dataclass(slots=True)
class StrategyScore:

    statistics: Statistics
    drawdown: Drawdown

    @property
    def score(self) -> int:

        score = 0

        # --------------------------------------------------
        # Profit Factor (30)
        # --------------------------------------------------

        pf = self.statistics.profit_factor

        if pf >= 2:
            score += 30
        elif pf >= 1.75:
            score += 25
        elif pf >= 1.50:
            score += 20
        elif pf >= 1.25:
            score += 10

        # --------------------------------------------------
        # Win Rate (20)
        # --------------------------------------------------

        wr = self.statistics.win_rate

        if wr >= 60:
            score += 20
        elif wr >= 55:
            score += 16
        elif wr >= 50:
            score += 14
        elif wr >= 45:
            score += 10

        # --------------------------------------------------
        # Drawdown (25)
        # --------------------------------------------------

        dd = self.drawdown.maximum_drawdown_percent

        if dd < 5:
            score += 25
        elif dd < 10:
            score += 20
        elif dd < 15:
            score += 12
        elif dd < 20:
            score += 6

        # --------------------------------------------------
        # Expectancy (15)
        # --------------------------------------------------

        exp = self.statistics.expectancy

        if exp > 500:
            score += 15
        elif exp > 250:
            score += 10
        elif exp > 100:
            score += 6

        # --------------------------------------------------
        # Average R (10)
        # --------------------------------------------------

        r = self.statistics.average_r

        if r >= 1:
            score += 10
        elif r >= .5:
            score += 7
        elif r >= .25:
            score += 4

        return min(score, 100)

    @property
    def rating(self) -> str:

        s = self.score

        if s >= 90:
            return "★★★★★"

        if s >= 80:
            return "★★★★☆"

        if s >= 70:
            return "★★★☆☆"

        if s >= 60:
            return "★★☆☆☆"

        return "★☆☆☆☆"

    @property
    def health(self) -> str:

        s = self.score

        if s >= 90:
            return "Excellent"

        if s >= 80:
            return "Very Good"

        if s >= 70:
            return "Good"

        if s >= 60:
            return "Average"

        return "Needs Improvement"

    def summary(self) -> str:

        return f"""
================ FalconBT Score ================

Score     : {self.score}/100

Rating    : {self.rating}

Health    : {self.health}

================================================
"""