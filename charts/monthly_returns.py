"""
FalconBT Monthly Returns Chart
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from charts.base_chart import BaseChart


class MonthlyReturns(BaseChart):

    def __init__(
        self,
        output_dir: Path,
    ) -> None:

        super().__init__(output_dir)

    def create(
        self,
        monthly_summary: pd.DataFrame,
    ) -> Path:

        self.create_figure()

        plt.bar(
            monthly_summary["month"],
            monthly_summary["net_pnl"],
        )

        plt.title(
            "Monthly Net Profit"
        )

        plt.xlabel(
            "Month"
        )

        plt.ylabel(
            "Net Profit"
        )

        plt.xticks(
            rotation=45,
        )

        self.apply_style()

        return self.save(
            "monthly_returns.png"
        )