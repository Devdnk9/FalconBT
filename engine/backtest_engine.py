"""
FalconBT Backtest Engine
"""

from __future__ import annotations
from core.position import Position
from config.backtest_config import BacktestConfig
from engine.exit.base_exit import ExitAction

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
        self.exit_strategy = config.exit_strategy
        print("=" * 60)
        print(type(self.exit_strategy))
        print(self.exit_strategy)
        print("=" * 60)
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
        self._close_remaining_positions(
            portfolio,
            market_data,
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
    # Finalize Backtest
    # ==========================================================

    def _close_remaining_positions(
        self,
        portfolio: Portfolio,
        market_data: dict[str, MarketData],
    ) -> None:
        """
        Close all remaining open positions using the
        last available intraday candle.

        Exit Reason:
            End of Backtest
        """

        if not portfolio.open_positions:
            return

        logger.info("")
        logger.info("=" * 60)
        logger.info("Closing Remaining Positions")
        logger.info("=" * 60)

        # list() because we'll modify the dictionary
        for symbol in list(portfolio.open_positions.keys()):

            position = portfolio.open_positions[symbol]

            market = market_data.get(symbol)

            if (
                market is None
                or not market.intraday
            ):
                logger.warning(
                    "%s -> No market data available for forced exit.",
                    symbol,
                )
                continue

            last_candle = market.intraday[-1]

            position.close(
                exit_price=last_candle.close,
                exit_time=last_candle.timestamp,
                reason="End of Backtest",
            )

            trade = portfolio.remove(symbol)

            self.stats["positions_closed"] += 1

            logger.info(
                "%s FORCE EXIT %.2f PnL %.2f",
                trade.symbol,
                trade.exit_price,
                trade.net_pnl,
            )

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

            decision = self.exit_strategy.evaluate(
                position,
                candle,
            )

            print("Decision:", decision)

            if decision is None:
                raise RuntimeError(
                    f"{type(self.exit_strategy).__name__}.evaluate() returned None"
                )

            if decision is None:
                raise RuntimeError(
                    "PartialProfitExit.evaluate() returned None"
                )

            # ==========================================================
            # HOLD
            # ==========================================================

            if decision.action is ExitAction.HOLD:
                continue

            # ==========================================================
            # PARTIAL EXIT
            # ==========================================================

            if decision.action is ExitAction.PARTIAL_EXIT:

                position.book_partial(
                    quantity=decision.quantity,
                    price=decision.price,
                    timestamp=candle.timestamp,
                )

                logger.info(
                    "%s TARGET-1 | Qty=%d | Price=%.2f | Remaining=%d",
                    position.symbol,
                    decision.quantity,
                    decision.price,
                    position.remaining_quantity,
                )

                continue

            # ==========================================================
            # FULL EXIT
            # ==========================================================

            if decision.action is ExitAction.FULL_EXIT:

                position.close(
                    exit_price=decision.price,
                    exit_time=candle.timestamp,
                    reason=decision.reason,
                )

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