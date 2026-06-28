from __future__ import annotations

# ============================================================
# Standard Library
# ============================================================

from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed,
)
from datetime import datetime, timedelta
from typing import Optional

# ============================================================
# Third Party
# ============================================================

import pandas as pd
import yfinance as yf
from tqdm import tqdm

# ============================================================
# Local Imports
# ============================================================

from config.settings import (
    DEFAULT_LOOKBACK_DAYS,
    YAHOO_TIMEOUT,
)

from core.enums import (
    DataInterval,
    DataProvider,
    Market,
)

from core.signal import Signal

from data.cache_manager import CacheManager
from data.candle import Candle
from data.market_data import MarketData

from utils.logger import get_logger

logger = get_logger(__name__)


class YahooDownloader:
    """
    Yahoo Finance Downloader.
    """

    def __init__(
        self,
        provider: DataProvider = DataProvider.YAHOO,
    ) -> None:

        self.provider = provider

        self.cache = CacheManager(provider)

    # ==========================================================
    # Public
    # ==========================================================

    def download_symbol(
        self,
        symbol: str,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        use_cache: bool = True,
    ) -> MarketData:
        """
        Download one symbol.

        Downloads both

        - 15 Minute
        - Daily

        Returns
        -------
        MarketData
        """

        symbol = symbol.upper()

        logger.info(
            "Downloading %s",
            symbol,
        )

        market = MarketData(symbol)

        intraday = self._download_interval(
            symbol=symbol,
            interval=DataInterval.MINUTE_15,
            start=start,
            end=end,
            use_cache=use_cache,
        )

        daily = self._download_interval(
            symbol=symbol,
            interval=DataInterval.DAY_1,
            start=start,
            end=end,
            use_cache=use_cache,
        )

        market.set_intraday(intraday)

        market.set_daily(daily)

        return market

    # ==========================================================
    # Download Multiple Symbols
    # ==========================================================

    def download_symbols(
        self,
        symbols: list[str],
        max_workers: int = 8,
        use_cache: bool = True,
    ) -> dict[str, MarketData]:
        """
        Download multiple symbols in parallel.

        Returns
        -------
        dict[str, MarketData]
        """

        symbols = sorted(
            {
                s.upper().strip()
                for s in symbols
            }
        )

        logger.info(
            "Downloading %d symbols...",
            len(symbols),
        )

        results: dict[str, MarketData] = {}

        with ThreadPoolExecutor(
            max_workers=max_workers,
        ) as executor:

            futures = {
                executor.submit(
                    self.download_symbol,
                    symbol,
                    None,
                    None,
                    use_cache,
                ): symbol
                for symbol in symbols
            }

            for future in tqdm(
                as_completed(futures),
                total=len(futures),
                desc="Downloading",
            ):

                symbol = futures[future]

                try:

                    results[symbol] = future.result()

                except Exception:

                    logger.exception(
                        "Failed downloading %s",
                        symbol,
                    )

        logger.info(
            "Downloaded %d symbols",
            len(results),
        )

        return results

    # ==========================================================
    # Download Signals
    # ==========================================================

    def download_signals(
        self,
        signals: list[Signal],
        use_cache: bool = True,
    ) -> dict[str, MarketData]:
        """
        Download all unique symbols contained
        in a list of Signal objects.
        """

        symbols = sorted(
            {
                signal.symbol
                for signal in signals
            }
        )

        return self.download_symbols(
            symbols=symbols,
            use_cache=use_cache,
        )

    # ==========================================================
    # Private
    # ==========================================================

    def _download_interval(
        self,
        symbol: str,
        interval: DataInterval,
        start: Optional[datetime],
        end: Optional[datetime],
        use_cache: bool,
    ) -> list[Candle]:
        """
        Download one timeframe.
        """

        if use_cache:

            if self.cache.exists(
                symbol,
                interval,
            ):

                logger.info(
                    "Using cache %s %s",
                    symbol,
                    interval.value,
                )

                return self.cache.load(
                    symbol,
                    interval,
                )

        candles = self._download_from_yahoo(
            symbol=symbol,
            interval=interval,
            start=start,
            end=end,
        )

        self.cache.save(
            candles,
            symbol=symbol,
            interval=interval,
        )

        return candles

    # ==========================================================
    # Yahoo
    # ==========================================================

    def _download_from_yahoo(
        self,
        symbol: str,
        interval: DataInterval,
        start: Optional[datetime],
        end: Optional[datetime],
    ) -> list[Candle]:
        """
        Download candles from Yahoo.
        """

        ticker = f"{symbol}.NS"

        if end is None:
            end = datetime.now()

        if start is None:

            if interval == DataInterval.MINUTE_15:

                # Yahoo only allows about 60 days
                start = end - timedelta(days=59)

            else:

                start = end - timedelta(
                    days=DEFAULT_LOOKBACK_DAYS
                )

        logger.info(
            "Yahoo %s %s",
            ticker,
            interval.value,
        )

        df = yf.download(
            tickers=ticker,
            start=start,
            end=end,
            interval=interval.value,
            progress=False,
            auto_adjust=False,
            timeout=YAHOO_TIMEOUT,
        )
        logger.info(
            "Yahoo columns: %s",
            list(df.columns),
        )

        print("\n========== DATAFRAME ==========")
        print(df.head())
        print()
        print(df.columns)
        print("===============================\n")

        if df.empty:

            logger.warning(
                "No data for %s",
                ticker,
            )

            return []

        return self._dataframe_to_candles(
            symbol=symbol,
            interval=interval,
            dataframe=df,
        )
    
    # ==========================================================
    # DataFrame Validation
    # ==========================================================

    def _validate_dataframe(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        """
        Normalize Yahoo Finance dataframe.

        Supports both classic and MultiIndex
        column layouts.
        """

        if df.empty:
            return df

        # --------------------------------------------------
        # Flatten MultiIndex columns
        # --------------------------------------------------

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # --------------------------------------------------
        # Remove timezone
        # --------------------------------------------------

        if getattr(df.index, "tz", None) is not None:
            df.index = df.index.tz_localize(None)

        # --------------------------------------------------
        # Standardize column names
        # --------------------------------------------------

        df.columns = [str(c).strip().title() for c in df.columns]

        required = [
            "Open",
            "High",
            "Low",
            "Close",
            "Volume",
        ]

        missing = [
            c
            for c in required
            if c not in df.columns
        ]

        if missing:

            raise ValueError(
                f"Yahoo dataframe missing columns: {missing}\n"
                f"Columns returned: {list(df.columns)}"
            )

        df = df.dropna(
            subset=[
                "Open",
                "High",
                "Low",
                "Close",
            ]
        )

        df = df.sort_index()

        df = df[~df.index.duplicated()]

        return df

    # ==========================================================
    # DataFrame -> Candle
    # ==========================================================

    def _dataframe_to_candles(
        self,
        symbol: str,
        interval: DataInterval,
        dataframe: pd.DataFrame,
    ) -> list[Candle]:
        """
        Convert Yahoo dataframe into immutable Candle objects.
        """

        dataframe = self._validate_dataframe(
            dataframe
        )

        candles: list[Candle] = []

        for timestamp, row in dataframe.iterrows():

            candle = Candle(
                symbol=symbol,
                timestamp=timestamp.to_pydatetime(),
                open=float(row.Open),
                high=float(row.High),
                low=float(row.Low),
                close=float(row.Close),
                volume=float(row.Volume),
                interval=interval,
                market=Market.NSE,
                provider=self.provider,
            )

            candles.append(candle)

        logger.info(
            "%s %s -> %d candles",
            symbol,
            interval.value,
            len(candles),
        )

        return candles