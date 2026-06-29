"""
FalconBT Base Chart

Shared functionality for all FalconBT charts.

Responsibilities
----------------
- Create matplotlib figures
- Apply common styling
- Save charts
- Close figures

Does NOT
--------
- Calculate analytics
- Read CSV
- Generate chart-specific plots
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt


class BaseChart:
    """
    Base class for all FalconBT charts.
    """

    def __init__(
        self,
        output_dir: Path,
        figsize: tuple[int, int] = (12, 6),
        dpi: int = 150,
    ) -> None:

        self.output_dir = output_dir
        self.figsize = figsize
        self.dpi = dpi

    # ==========================================================
    # Figure
    # ==========================================================

    def create_figure(self) -> None:
        """
        Create a new matplotlib figure.
        """

        plt.figure(figsize=self.figsize)

    # ==========================================================
    # Style
    # ==========================================================

    def apply_style(self) -> None:
        """
        Apply FalconBT chart styling.
        """

        plt.grid(
            alpha=0.30,
            linestyle="--",
        )

        plt.tight_layout()

    # ==========================================================
    # Save
    # ==========================================================

    def save(
        self,
        filename: str,
    ) -> Path:
        """
        Save the current chart.
        """

        path = self.output_dir / filename

        plt.savefig(
            path,
            dpi=self.dpi,
            bbox_inches="tight",
        )

        plt.close()

        return path