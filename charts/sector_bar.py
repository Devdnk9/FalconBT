"""
FalconBT Sector Bar Chart

Plots net profit by sector.

Responsibilities
----------------
- Plot sector profitability
- Save PNG

Does NOT
--------
- Calculate analytics
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from charts.base_chart import BaseChart


class SectorBar(BaseChart):
    """
    Bar chart of sector profitability.
    """

    def __init__(
        self,
        output_dir: Path,
    ) -> None:

        super().__init__(output_dir)

    def create(
        self,
        sector_summary: pd.DataFrame,
    ) -> Path:

        self.create_figure()

        plt.bar(
            sector_summary["sector"],
            sector_summary["net_pnl"],
        )

        plt.title(
            "Net Profit by Sector"
        )

        plt.xlabel(
            "Sector"
        )

        plt.ylabel(
            "Net Profit"
        )

        plt.xticks(
            rotation=45,
            ha="right",
        )

        self.apply_style()

        return self.save(
            "sector_bar.png"
        )