"""
FalconBT HTML Report

Generates the HTML dashboard from the template.
"""

from __future__ import annotations

from pathlib import Path

from reports.analytics import Analytics
from reports.drawdown import Drawdown
from reports.equity import Equity
from reports.score import StrategyScore
from reports.statistics import Statistics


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
        stats: Statistics,
        equity: Equity,
        drawdown: Drawdown,
        score: StrategyScore,
        analytics: Analytics,
    ) -> Path:
        """
        Generate report.html.
        """

        html = self.template.read_text(
            encoding="utf-8"
        )

        # ------------------------------------------------------
        # Safe analytics
        # ------------------------------------------------------

        best_sector = "-"

        if not analytics.sector_summary.empty:
            best_sector = (
                analytics
                .sector_summary
                .iloc[0]["sector"]
            )

        best_marketcap = "-"

        if not analytics.marketcap_summary.empty:
            best_marketcap = (
                analytics
                .marketcap_summary
                .iloc[0]["market_cap"]
            )

        # ------------------------------------------------------
        # Strategy Health Icon
        # ------------------------------------------------------

        if score.score >= 90:
            health_icon = "🟢"

        elif score.score >= 75:
            health_icon = "🟡"

        else:
            health_icon = "🔴"

        # ------------------------------------------------------
        # Template replacements
        # ------------------------------------------------------

        replacements = {

            # =============================
            # Portfolio
            # =============================

            "{{INITIAL_CAPITAL}}":
                f"{equity.initial_capital:,.2f}",

            "{{FINAL_EQUITY}}":
                f"{equity.final_equity:,.2f}",

            "{{NET_PROFIT}}":
                f"{stats.net_profit:,.2f}",

            # =============================
            # Statistics
            # =============================

            "{{WIN_RATE}}":
                f"{stats.win_rate:.2f}%",

            "{{PROFIT_FACTOR}}":
                f"{stats.profit_factor:.2f}",

            "{{AVERAGE_R}}":
                f"{stats.average_r:.2f}",

            "{{EXPECTANCY}}":
                f"{stats.expectancy:,.2f}",

            "{{TOTAL_TRADES}}":
                str(stats.total_trades),

            # =============================
            # Drawdown
            # =============================

            "{{MAX_DRAWDOWN}}":
                f"{drawdown.maximum_drawdown_percent:.2f}%",

            # =============================
            # Strategy Score
            # =============================

            "{{SCORE}}":
                str(score.score),

            "{{RATING}}":
                score.rating,

            "{{HEALTH}}":
                score.health,

            "{{HEALTH_ICON}}":
                health_icon,

            # =============================
            # Exit Engine KPIs
            # =============================

            "{{TARGET1_RATE}}":
                f"{stats.target1_hit_rate:.2f}%",

            "{{TARGET2_RATE}}":
                f"{stats.target2_hit_rate:.2f}%",

            "{{BREAKEVEN_RATE}}":
                f"{stats.breakeven_rate:.2f}%",

            "{{AVG_PARTIAL}}":
                f"{stats.average_partial_profit:,.2f}",

            # =============================
            # Analytics
            # =============================

            "{{BEST_SECTOR}}":
                best_sector,

            "{{BEST_MARKETCAP}}":
                best_marketcap,
        }

        # ------------------------------------------------------
        # Replace placeholders
        # ------------------------------------------------------

        for key, value in replacements.items():

            html = html.replace(
                key,
                str(value),
            )

        # ------------------------------------------------------
        # Save
        # ------------------------------------------------------
        html = html.replace(
            "{{BEST_TRADES}}",
            self._trade_table(
                analytics.best_trade_objects
            ),
        )

        html = html.replace(
            "{{WORST_TRADES}}",
            self._trade_table(
                analytics.worst_trade_objects
            ),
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
    
    def _trade_table(
        self,
        trades: list,
    ) -> str:
        """
        Build HTML rows from Trade objects.
        """

        rows = ""

        for trade in trades:

            rows += f"""
            <tr>
                <td>{trade.symbol}</td>
                <td>{trade.entry_price:.2f}</td>
                <td>{trade.exit_price:.2f}</td>
                <td>{trade.net_pnl:,.2f}</td>
                <td>{trade.r_multiple:.2f}</td>
                <td>{trade.exit_reason}</td>
            </tr>
            """

        return rows