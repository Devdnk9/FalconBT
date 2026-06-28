"""
FalconBT Cache Manager

Responsible for managing cached market data.

Responsibilities
----------------
- Build cache file paths
- Save candles
- Load candles
- Check cache existence
- Delete cache
- Clear cache
- Determine cache age
"""

# ============================================================
# Standard Library
# ============================================================

from datetime import datetime, timedelta
from pathlib import Path
import shutil

# ============================================================
# Local Imports
# ============================================================

from config.settings import CACHE_ROOT
from core.enums import DataInterval, DataProvider
from data.cache import CandleCache
from data.candle import Candle
from utils.logger import get_logger

logger = get_logger(__name__)


class CacheManager:

    def __init__(
        self,
        provider: DataProvider = DataProvider.YAHOO,
    ) -> None:

        self.provider = provider

    # ========================================================

    def get_cache_path(
        self,
        symbol: str,
        interval: DataInterval,
    ) -> Path:
        """
        Returns the cache path for a symbol.
        """

        folder = (
            CACHE_ROOT
            / self.provider.value
            / interval.value
        )

        folder.mkdir(
            parents=True,
            exist_ok=True,
        )

        return folder / f"{symbol.upper()}.parquet"

    # ========================================================

    def exists(
        self,
        symbol: str,
        interval: DataInterval,
    ) -> bool:

        return self.get_cache_path(
            symbol,
            interval,
        ).exists()

    # ========================================================

    def save(
        self,
        candles: list[Candle],
        symbol: str,
        interval: DataInterval,
    ) -> None:

        CandleCache.save(
            candles,
            self.get_cache_path(
                symbol,
                interval,
            ),
        )

    # ========================================================

    def load(
        self,
        symbol: str,
        interval: DataInterval,
    ) -> list[Candle]:

        return CandleCache.load(
            self.get_cache_path(
                symbol,
                interval,
            )
        )

    # ========================================================

    def delete(
        self,
        symbol: str,
        interval: DataInterval,
    ) -> None:

        file = self.get_cache_path(
            symbol,
            interval,
        )

        if file.exists():
            file.unlink()

            logger.info(
                "Deleted cache %s",
                file.name,
            )

    # ========================================================

    def clear(self) -> None:
        """
        Deletes all cached files.
        """

        provider_folder = (
            CACHE_ROOT /
            self.provider.value
        )

        if provider_folder.exists():

            shutil.rmtree(provider_folder)

            logger.warning(
                "Cache cleared for %s",
                self.provider.value,
            )

    # ========================================================

    def cache_age(
        self,
        symbol: str,
        interval: DataInterval,
    ) -> timedelta | None:

        file = self.get_cache_path(
            symbol,
            interval,
        )

        if not file.exists():
            return None

        modified = datetime.fromtimestamp(
            file.stat().st_mtime
        )

        return datetime.now() - modified

    # ========================================================

    def is_cache_valid(
        self,
        symbol: str,
        interval: DataInterval,
        max_age_hours: int = 24,
    ) -> bool:

        age = self.cache_age(
            symbol,
            interval,
        )

        if age is None:
            return False

        return age < timedelta(
            hours=max_age_hours
        )