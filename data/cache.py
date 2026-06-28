"""
FalconBT Cache

Responsible for converting Candle objects
to and from Parquet files.

This module knows NOTHING about Yahoo,
strategies, or backtesting.
"""

# ============================================================
# Standard Library
# ============================================================

from pathlib import Path

# ============================================================
# Third Party
# ============================================================

import pandas as pd

# ============================================================
# Local Imports
# ============================================================

from data.candle import Candle
from utils.logger import get_logger
from core.enums import (
    DataInterval,
    Market,
    DataProvider,
)

logger = get_logger(__name__)


class CandleCache:
    """
    Handles Parquet serialization.
    """

    @staticmethod
    def save(
        candles: list[Candle],
        file_path: str | Path,
    ) -> None:

        file_path = Path(file_path)

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if not candles:
            logger.warning("No candles to save.")
            return

        df = pd.DataFrame(
            [
                {
                    "symbol": c.symbol,
                    "timestamp": c.timestamp,
                    "open": c.open,
                    "high": c.high,
                    "low": c.low,
                    "close": c.close,
                    "volume": c.volume,
                    "interval": c.interval.value,
                    "market": c.market.value,
                    "provider": c.provider.value,
                }
                for c in candles
            ]
        )

        df.to_parquet(
            file_path,
            index=False,
        )

        logger.info(
            "Saved %d candles -> %s",
            len(df),
            file_path,
        )

    @staticmethod
    def load(
        file_path: str | Path,
    ) -> list[Candle]:

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        df = pd.read_parquet(file_path)

        candles = [
            Candle(
                symbol=row.symbol,
                timestamp=row.timestamp.to_pydatetime(),
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                volume=row.volume,
                interval=DataInterval(row.interval),
                market=Market(row.market),
                provider=DataProvider(row.provider),
            )
            for row in df.itertuples(index=False)
        ]

        logger.info(
            "Loaded %d candles <- %s",
            len(candles),
            file_path,
        )

        return candles