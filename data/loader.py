"""
FalconBT Signal Loader

Loads trading signals from CSV files and converts them into
Signal objects.

Responsibilities
----------------
- Read CSV
- Normalize column names
- Validate required columns
- Normalize data
- Convert date column to datetime
- Create Signal objects

The loader does NOT perform:
- Backtesting
- Position sizing
- Stop-loss calculation
- Market data downloading
"""

# ============================================================================
# Standard Library
# ============================================================================

from pathlib import Path
from typing import Any

# ============================================================================
# Third Party
# ============================================================================

import pandas as pd

# ============================================================================
# Local Imports
# ============================================================================

from core.signal import Signal
from core.enums import TradeSide
from utils.logger import get_logger

logger = get_logger(__name__)


class SignalLoader:
    """
    Loads trading signals from a CSV file.
    """

    REQUIRED_COLUMNS = (
        "date",
        "symbol",
        "marketcapname",
        "sector",
    )

    def __init__(self, side: TradeSide = TradeSide.SELL):
        self.side = side

    # =======================================================================
    # Public
    # =======================================================================

    def load(self, csv_file: str | Path) -> list[Signal]:
        """
        Load trading signals from CSV.

        Parameters
        ----------
        csv_file : str | Path
            CSV file path.

        Returns
        -------
        list[Signal]
        """

        csv_file = Path(csv_file)

        logger.info("Loading signals from %s", csv_file)

        if not csv_file.is_file():
            raise FileNotFoundError(f"CSV file not found: {csv_file}")

        df = self._read_csv(csv_file)

        logger.info("Read %d rows from CSV", len(df))

        df = self._normalize_columns(df)

        self._validate_columns(df)

        df = self._normalize_dataframe(df)

        signals = [
            self._create_signal(row)
            for row in df.itertuples(index=False)
        ]

        logger.info(
            "Created %d Signal objects from %s",
            len(signals),
            csv_file.name,
        )

        return signals

    # =======================================================================
    # Private
    # =======================================================================

    def _read_csv(self, csv_file: Path) -> pd.DataFrame:
        """
        Read CSV file.
        """

        try:
            return pd.read_csv(csv_file)

        except Exception:
            logger.exception("Unable to read CSV: %s", csv_file)
            raise

    def _normalize_columns(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Normalize column names.
        """

        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
        )

        return df

    def _validate_columns(
        self,
        df: pd.DataFrame
    ) -> None:
        """
        Validate required columns.
        """

        missing = [
            column
            for column in self.REQUIRED_COLUMNS
            if column not in df.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

    def _normalize_dataframe(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Normalize dataframe values.
        """

        # -------------------------------------------------------------
        # Symbol
        # -------------------------------------------------------------

        df["symbol"] = (
            df["symbol"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        # -------------------------------------------------------------
        # Sector
        # -------------------------------------------------------------

        df["sector"] = (
            df["sector"]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

        # -------------------------------------------------------------
        # Market Cap
        # -------------------------------------------------------------

        df["marketcapname"] = (
            df["marketcapname"]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

        # -------------------------------------------------------------
        # Date
        # -------------------------------------------------------------

        df["date"] = self._parse_dates(
            df["date"]
        )

        # -------------------------------------------------------------
        # Remove rows with missing mandatory values
        # -------------------------------------------------------------

        df = df.dropna(
            subset=[
                "date",
                "symbol",
            ]
        )

        # -------------------------------------------------------------
        # Remove duplicate signals
        # -------------------------------------------------------------

        before = len(df)

        df = df.drop_duplicates(
            subset=["date", "symbol"]
        )

        removed = before - len(df)

        if removed:
            logger.info(
                "Removed %d duplicate signals",
                removed,
            )

        # -------------------------------------------------------------
        # Sort chronologically
        # -------------------------------------------------------------

        df = (
            df.sort_values("date")
              .reset_index(drop=True)
        )

        return df

    def _create_signal(
        self,
        row: Any,
    ) -> Signal:
        """
        Convert dataframe row into Signal object.
        """

        return Signal(
            symbol=row.symbol,
            signal_time=row.date.to_pydatetime(),
            side=self.side,
            sector=row.sector,
            market_cap=row.marketcapname,
        )
    
    def _parse_dates(
        self,
        series: pd.Series,
    ) -> pd.Series:
        """
        Parse supported Chartink date formats.
        """

        formats = (
            "%d-%m-%Y %I:%M %p",
            "%d-%m-%Y %H:%M",
            "%Y-%m-%d %H:%M:%S",
        )

        series = series.astype(str).str.upper()

        for fmt in formats:
            try:
                return pd.to_datetime(
                    series,
                    format=fmt,
                    errors="raise",
                )
            except Exception:
                pass

        raise ValueError(
            "Unsupported datetime format in signals.csv"
        )

# ============================================================================
# Local Test
# ============================================================================

if __name__ == "__main__":

    loader = SignalLoader()

    signals = loader.load(
        "input/signals/signals.csv"
    )

    logger.info("Loaded %d signals", len(signals))

    for signal in signals[:5]:
        print(signal)