"""
FalconBT Backtest Engine
"""

from __future__ import annotations
from core.position import Position
from config.backtest_config import BacktestConfig

from core.signal import Signal
from core.portfolio import Portfolio

from data.market_data import MarketData
from data.candle import Candle

from risk.risk_manager import RiskManager

from utils.logger import get_logger

logger = get_logger(__name__)


class BacktestEngine:

    def __init__(
        self,
        config: BacktestConfig,
    ) -> None:

        self.config = config
        self.risk_manager = RiskManager(config)
        self.debug = True
        self.stats = {
            "signals": 0,
            "entry_found": 0,
            "missing_market_data": 0,
            "missing_entry": 0,
            "positions_opened": 0,
            "positions_closed": 0,
        }

    # ==========================================================
    # Public
    # ==========================================================

    def run(
        self,
        signals: list[Signal],
        market_data: dict[str, MarketData],
    ) -> Portfolio:

        logger.info("=" * 60)
        logger.info("FalconBT Started")
        logger.info("=" * 60)

        portfolio = Portfolio(self.config)

        signals = sorted(
            signals,
            key=lambda s: s.signal_time,
        )

        for signal in signals:
            self.stats["signals"] += 1
            market = market_data.get(signal.symbol)

            if market is None:
                self.stats["missing_market_data"] += 1
                continue

            self._process_signal(
                portfolio,
                signal,
                market,
            )

        logger.info("=" * 60)
        logger.info("FalconBT Finished")
        logger.info("=" * 60)

        logger.info("")
        logger.info("=" * 60)
        logger.info("Execution Summary")
        logger.info("=" * 60)

        for key, value in self.stats.items():
            logger.info("%-20s : %d", key, value)

        return portfolio

    # ==========================================================
    # Signal Processing
    # ==========================================================

    def _process_signal(
        self,
        portfolio: Portfolio,
        signal: Signal,
        market: MarketData,
    ) -> None:

        # ---------------------------------------------------------
        # Find entry candle
        # ---------------------------------------------------------

        entry = self._find_entry_candle(
            signal,
            market,
        )

        if entry is None:

            self.stats["missing_entry"] += 1

            logger.warning(
                "%s -> No entry candle",
                signal.symbol,
            )

            return

        self.stats["entry_found"] += 1

        # ---------------------------------------------------------
        # Previous Day High
        # ---------------------------------------------------------

        stop_price = self._get_previous_day_high(
            entry,
            market,
        )
        logger.info("")
        logger.info("ENTRY VALIDATION")
        logger.info("----------------------------")
        logger.info("Signal Time : %s", signal.signal_time)
        logger.info("Entry Time  : %s", entry.timestamp)
        logger.info("Entry Open  : %.2f", entry.open)
        logger.info("Previous Day High : %.2f", stop_price)
        logger.info("")

        if stop_price is None:

            logger.warning(
                "%s -> Previous day not found",
                signal.symbol,
            )

            return

        # ---------------------------------------------------------
        # Quantity
        # ---------------------------------------------------------

        quantity = self.risk_manager.calculate_quantity(
            entry_price=entry.open,
            stop_price=stop_price,
        )

        if quantity <= 0:

            logger.warning(
                "%s -> Quantity is zero",
                signal.symbol,
            )

            return

        # ---------------------------------------------------------
        # Position
        # ---------------------------------------------------------

        position = Position(
            signal=signal,
            quantity=quantity,
        )

        position.enter(
            entry_price=entry.open,
            entry_time=entry.timestamp,
            quantity=quantity,
            initial_stop=stop_price,
        )
        if self.debug:

            logger.info("")
            logger.info("=" * 60)
            logger.info("NEW TRADE")
            logger.info("=" * 60)

            logger.info("Symbol      : %s", signal.symbol)
            logger.info("Signal Time : %s", signal.signal_time)
            logger.info("Entry Time  : %s", entry.timestamp)
            logger.info("Entry Price : %.2f", entry.open)
            logger.info("Stop Loss   : %.2f", stop_price)
            logger.info("Quantity    : %d", quantity)


        # ---------------------------------------------------------
        # Portfolio
        # ---------------------------------------------------------

        try:

            portfolio.add(position)

            self.stats["positions_opened"] += 1
            self._walk_position(
                portfolio,
                position,
                market,
            )
            logger.info(
                "%s SHORT @ %.2f Qty=%d Stop=%.2f",
                signal.symbol,
                entry.open,
                quantity,
                stop_price,
            )

        except ValueError as exc:

            logger.warning(
                "%s -> %s",
                signal.symbol,
                exc,
            )

    def _walk_position(
        self,
        portfolio: Portfolio,
        position: Position,
        market: MarketData,
    ) -> None:
        """
        Walk forward candle-by-candle until the position exits.
        """

        started = False

        for candle in market.intraday:

            # Skip candles before entry
            if not started:

                if candle.timestamp == position.entry_time:
                    started = True

                continue

            closed = position.process_candle(candle)

            if closed:

                trade = portfolio.remove(
                    position.symbol
                )
                self.stats["positions_closed"] += 1

                logger.info(
                    "%s EXIT %.2f PnL %.2f",
                    trade.symbol,
                    trade.exit_price,
                    trade.net_pnl,
                )

                return

    # ==========================================================
    # Helpers
    # ==========================================================

    def _find_entry_candle(
        self,
        signal: Signal,
        market: MarketData,
    ) -> Candle | None:

        for candle in market.intraday:

            if candle.timestamp > signal.signal_time:
                return candle

        return None
    


    def _get_previous_day_high(
        self,
        entry: Candle,
        market: MarketData,
    ) -> float | None:
        """
        Return the previous trading day's HIGH.
        """

        previous = None

        for candle in sorted(
            market.daily,
            key=lambda c: c.timestamp,
        ):

            if candle.timestamp.date() < entry.timestamp.date():
                previous = candle
            else:
                break

        if previous is None:
            return None

        logger.info(
            "Previous Day: %s  High=%.2f",
            previous.timestamp.date(),
            previous.high,
        )

        return previous.high