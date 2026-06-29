"""
FalconBT HTML Report

Generates a complete HTML report from the template.
"""

from __future__ import annotations

from pathlib import Path

from reports.statistics import Statistics
from reports.equity import Equity
from reports.drawdown import Drawdown
from reports.score import StrategyScore


class HTMLReport:
    """
    Generates the FalconBT HTML report.
    """

    def __init__(
        self,
        output_dir: Path,
    ) -> None:

        self.output_dir = output_dir

        self.template = (
            Path("templates")
            / "report.html"
        )

    # ==========================================================
    # Public
    # ==========================================================

    def generate(
        self,
        statistics: Statistics,
        equity: Equity,
        drawdown: Drawdown,
        score: StrategyScore,
    ) -> Path:
        """
        Generate report.html
        """

        html = self.template.read_text(
            encoding="utf-8"
        )

        replacements = {

            "{{INITIAL_CAPITAL}}":
                f"{equity.initial_capital:,.2f}",

            "{{FINAL_EQUITY}}":
                f"{equity.final_equity:,.2f}",

            "{{NET_PROFIT}}":
                f"{statistics.net_profit:,.2f}",

            "{{WIN_RATE}}":
                f"{statistics.win_rate:.2f}%",

            "{{PROFIT_FACTOR}}":
                f"{statistics.profit_factor:.2f}",

            "{{MAX_DRAWDOWN}}":
                f"{drawdown.maximum_drawdown_percent:.2f}%",

            "{{SCORE}}":
                score.score,

            "{{RATING}}":
                score.rating,

            "{{HEALTH}}":
                score.health,

            "{{AVERAGE_R}}":
                f"{statistics.average_r:.2f}",

            "{{EXPECTANCY}}":
                f"{statistics.expectancy:,.2f}",

            "{{TOTAL_TRADES}}":
                statistics.total_trades,    

        }

        if score.score >= 90:
            icon = "🟢"

        elif score.score >= 75:
            icon = "🟡"

        else:
            icon = "🔴"

        replacements["{{HEALTH_ICON}}"] = icon

        for key, value in replacements.items():

            html = html.replace(
                key,
                str(value),
            )

        report = (
            self.output_dir
            / "report.html"
        )

        report.write_text(
            html,
            encoding="utf-8",
        )

        return report