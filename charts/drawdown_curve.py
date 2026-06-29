"""
FalconBT Drawdown Curve

Plots portfolio drawdown over completed trades.

Responsibilities
----------------
- Plot drawdown percentage
- Save chart

Does NOT
--------
- Calculate drawdowns
- Export CSV
"""

from __future__ import annotations

import pandas as pd
import matplotlib.pyplot as plt

from charts.base_chart import BaseChart


class DrawdownCurve(BaseChart):
    """
    Creates the drawdown curve.
    """

    def create(
        self,
        equity: pd.DataFrame,
    ):

        self.create_figure()

        plt.plot(
            equity["trade_number"],
            equity["drawdown_pct"],
            linewidth=2,
            color="red",
            label="Drawdown %",
        )

        plt.fill_between(
            equity["trade_number"],
            equity["drawdown_pct"],
            alpha=0.25,
            color="red",
        )

        plt.title(
            "FalconBT Drawdown Curve"
        )

        plt.xlabel(
            "Trade Number"
        )

        plt.ylabel(
            "Drawdown (%)"
        )

        plt.legend()

        self.apply_style()

        return self.save(
            "drawdown_curve.png"
        )