"""
FalconBT Strategy Analytics

Analyzes completed trades to discover where
the trading strategy performs best.

Responsibilities
----------------
- Sector analysis
- Market-cap analysis
- Weekday analysis
- Best/Worst trades
- Holding period analysis

Does NOT
--------
- Calculate statistics
- Export CSV
- Plot charts
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from core.trade import Trade


@dataclass(slots=True)
class Analytics:
    """
    Strategy analytics.
    """

    trades: list[Trade]

    # ==========================================================
    # DataFrame
    # ==========================================================

    @property
    def dataframe(self) -> pd.DataFrame:

        rows = []

        for trade in self.trades:

            hold_hours = (
                trade.exit_time - trade.entry_time
            ).total_seconds() / 3600

            rows.append(
                {
                    "symbol": trade.symbol,
                    "sector": trade.sector,
                    "market_cap": trade.market_cap,
                    "entry_time": trade.entry_time,
                    "exit_time": trade.exit_time,
                    "weekday": trade.entry_time.strftime("%A"),
                    "holding_hours": hold_hours,
                    "net_pnl": trade.net_pnl,
                    "winner": trade.net_pnl > 0,
                }
            )

        return pd.DataFrame(rows)

    # ==========================================================
    # Sector Analysis
    # ==========================================================

    @property
    def sector_summary(self) -> pd.DataFrame:

        return (
            self.dataframe
            .groupby("sector")
            .agg(
                trades=("symbol", "count"),
                wins=("winner", "sum"),
                net_pnl=("net_pnl", "sum"),
                avg_pnl=("net_pnl", "mean"),
            )
            .reset_index()
            .sort_values(
                "net_pnl",
                ascending=False,
            )
        )

    # ==========================================================
    # Market Cap Analysis
    # ==========================================================

    @property
    def marketcap_summary(self) -> pd.DataFrame:

        return (
            self.dataframe
            .groupby("market_cap")
            .agg(
                trades=("symbol", "count"),
                wins=("winner", "sum"),
                net_pnl=("net_pnl", "sum"),
                avg_pnl=("net_pnl", "mean"),
            )
            .reset_index()
            .sort_values(
                "net_pnl",
                ascending=False,
            )
        )

    # ==========================================================
    # Weekday Analysis
    # ==========================================================

    @property
    def weekday_summary(self) -> pd.DataFrame:

        order = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
        ]

        return (
            self.dataframe
            .groupby("weekday")
            .agg(
                trades=("symbol", "count"),
                wins=("winner", "sum"),
                net_pnl=("net_pnl", "sum"),
                avg_pnl=("net_pnl", "mean"),
            )
            .reindex(order)
            .reset_index()
        )

    # ==========================================================
    # Monthly Analysis
    # ==========================================================

    @property
    def monthly_summary(self) -> pd.DataFrame:

        df = self.dataframe.copy()

        df["month"] = (
            pd.to_datetime(
                df["exit_time"]
            ).dt.strftime("%Y-%m")
        )

        return (
            df.groupby("month")
            .agg(
                trades=("symbol", "count"),
                net_pnl=("net_pnl", "sum"),
            )
            .reset_index()
        )

    # ==========================================================
    # Best Trades
    # ==========================================================

    @property
    def best_trades(self) -> pd.DataFrame:

        return (
            self.dataframe
            .sort_values(
                "net_pnl",
                ascending=False,
            )
            .head(10)
        )

    # ==========================================================
    # Worst Trades
    # ==========================================================

    @property
    def worst_trades(self) -> pd.DataFrame:

        return (
            self.dataframe
            .sort_values(
                "net_pnl",
                ascending=True,
            )
            .head(10)
        )
    
    @property
    def best_trade_objects(self) -> list[Trade]:
        """
        Top 10 winning Trade objects.
        """

        return sorted(
            self.trades,
            key=lambda t: t.net_pnl,
            reverse=True,
        )[:10]
    
    @property
    def worst_trade_objects(self) -> list[Trade]:
        """
        Top 10 losing Trade objects.
        """

        return sorted(
        self.trades,
        key=lambda t: t.net_pnl,
    )[:10]

    # ==========================================================
    # Summary
    # ==========================================================

    def summary(self) -> str:

        best_sector = self.sector_summary.iloc[0]["sector"]
        best_marketcap = self.marketcap_summary.iloc[0]["market_cap"]   

        return f"""
================ FalconBT Analytics ================

Trades Analysed        : {len(self.trades)}

Best Sector            : {best_sector}

Best Market Cap        : {best_marketcap}

Average Holding Hours  : {self.dataframe['holding_hours'].mean():.2f}

Best Trade             : {self.best_trades.iloc[0]['net_pnl']:,.2f}

Worst Trade            : {self.worst_trades.iloc[0]['net_pnl']:,.2f}

====================================================
"""