"""
FalconBT Market Cap Bar Chart

Plots net profit by market capitalization.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from charts.base_chart import BaseChart


class MarketCapBar(BaseChart):
    """
    Bar chart of market cap profitability.
    """

    def __init__(
        self,
        output_dir: Path,
    ) -> None:

        super().__init__(output_dir)

    def create(
        self,
        marketcap_summary: pd.DataFrame,
    ) -> Path:

        self.create_figure()

        plt.bar(
            marketcap_summary["market_cap"],
            marketcap_summary["net_pnl"],
        )

        plt.title(
            "Net Profit by Market Cap"
        )

        plt.xlabel(
            "Market Cap"
        )

        plt.ylabel(
            "Net Profit"
        )

        self.apply_style()

        return self.save(
            "marketcap_bar.png"
        )