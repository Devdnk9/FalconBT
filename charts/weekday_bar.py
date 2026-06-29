"""
FalconBT Weekday Bar Chart
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from charts.base_chart import BaseChart


class WeekdayBar(BaseChart):

    def __init__(
        self,
        output_dir: Path,
    ) -> None:

        super().__init__(output_dir)

    def create(
        self,
        weekday_summary: pd.DataFrame,
    ) -> Path:

        self.create_figure()

        plt.bar(
            weekday_summary["weekday"],
            weekday_summary["net_pnl"],
        )

        plt.title(
            "Net Profit by Weekday"
        )

        plt.xlabel(
            "Weekday"
        )

        plt.ylabel(
            "Net Profit"
        )

        self.apply_style()

        return self.save(
            "weekday_bar.png"
        )