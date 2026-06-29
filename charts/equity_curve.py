"""
FalconBT Equity Curve

Creates the portfolio equity curve.

Responsibilities
----------------
- Plot equity timeline
- Save PNG chart

Does NOT
--------
- Calculate equity
- Export CSV
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from charts.base_chart import BaseChart


class EquityCurve(BaseChart):

    # ==========================================================
    # Public
    # ==========================================================

    def create(
        self,
        equity: pd.DataFrame,
    ) -> Path:
        """
        Create equity curve.

        Parameters
        ----------
        equity
            Equity timeline dataframe.

        Returns
        -------
        Path
        """

        
        self.create_figure()


        plt.plot(
            equity["trade_number"],
            equity["equity"],
            linewidth=2,
            label="Equity",
        )

        plt.title(
            "FalconBT Equity Curve"
        )

        plt.xlabel(
            "Trade Number"
        )

        plt.ylabel(
            "Portfolio Equity"
        )

        plt.legend()
        self.apply_style()

        return self.save(
            "equity_curve.png"
        )
