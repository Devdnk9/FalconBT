"""
FalconBT Exit Manager

Centralised exit decision engine.

Responsibilities
----------------
- Initial Stop Loss
- Partial Profit Target
- Break-even Stop
- Final Profit Target
- End-of-Backtest Exit

Does NOT
--------
- Update portfolio
- Close trades
- Record statistics
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class ExitAction(Enum):
    """
    Action requested by ExitManager.
    """

    HOLD = auto()

    PARTIAL_EXIT = auto()

    FULL_EXIT = auto()


@dataclass(slots=True)
class ExitDecision:
    """
    Result returned by ExitManager.
    """

    action: ExitAction

    reason: str = ""

    quantity: int = 0

    price: float = 0.0


class ExitManager:
    """
    FalconBT exit engine.
    """

    PARTIAL_TARGET = 0.03

    FINAL_TARGET = 0.05

    def evaluate(
        self,
        position,
        candle,
        end_of_backtest: bool = False,
    ) -> ExitDecision:

        # --------------------------------------------------
        # Already closed
        # --------------------------------------------------

        if position.closed:

            return ExitDecision(
                ExitAction.HOLD
            )

        # --------------------------------------------------
        # End Of Backtest
        # --------------------------------------------------

        if end_of_backtest:

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason="End of Backtest",
                quantity=position.remaining_quantity,
                price=candle.close,
            )

        # --------------------------------------------------
        # SHORT POSITION
        # --------------------------------------------------

        if position.is_short:

            return self._evaluate_short(
                position,
                candle,
            )

        # --------------------------------------------------
        # LONG POSITION
        # --------------------------------------------------

        return self._evaluate_long(
            position,
            candle,
        )

    # ======================================================
    # SHORT
    # ======================================================

    def _evaluate_short(
        self,
        position,
        candle,
    ) -> ExitDecision:

        entry = position.entry_price

        stop = position.stop_price

        partial_price = entry * (
            1 - self.PARTIAL_TARGET
        )

        final_price = entry * (
            1 - self.FINAL_TARGET
        )

        # ----------------------------------------------
        # Initial Stop / Break Even
        # ----------------------------------------------

        if candle.high >= stop:

            reason = (
                "Break Even"
                if position.break_even_active
                else "Stop Loss"
            )

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason=reason,
                quantity=position.remaining_quantity,
                price=stop,
            )

        # ----------------------------------------------
        # Partial Profit
        # ----------------------------------------------

        if (
            not position.partial_exit_done
            and candle.low <= partial_price
        ):

            return ExitDecision(
                action=ExitAction.PARTIAL_EXIT,
                reason="Target 1",
                quantity=qty,
                price=partial_price,
            )

            qty = (
                position.remaining_quantity // 2
            )

            return ExitDecision(
                action=ExitAction.PARTIAL_EXIT,
                reason="Target 1",
                quantity=qty,
                price=partial_price,
            )

        # ----------------------------------------------
        # Final Target
        # ----------------------------------------------

        if (
            position.partial_exit_done
            and candle.low <= final_price
        ):

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason="Target 2",
                quantity=position.remaining_quantity,
                price=final_price,
            )

        return ExitDecision(
            ExitAction.HOLD
        )

    # ======================================================
    # LONG
    # ======================================================

    def _evaluate_long(
        self,
        position,
        candle,
    ) -> ExitDecision:

        entry = position.entry_price

        stop = position.stop_price

        partial_price = entry * (
            1 + self.PARTIAL_TARGET
        )

        final_price = entry * (
            1 + self.FINAL_TARGET
        )

        # ----------------------------------------------
        # Initial Stop / Break Even
        # ----------------------------------------------

        if candle.low <= stop:

            reason = (
                "Break Even"
                if position.break_even_active
                else "Stop Loss"
            )

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason=reason,
                quantity=position.remaining_quantity,
                price=stop,
            )

        # ----------------------------------------------
        # Partial Profit
        # ----------------------------------------------

        if (
            not position.partial_exit_done
            and candle.high >= partial_price
        ):

            position.partial_exit_done = True

            position.break_even_active = True

            position.stop_price = entry

            qty = (
                position.remaining_quantity // 2
            )

            return ExitDecision(
                action=ExitAction.PARTIAL_EXIT,
                reason="Target 1",
                quantity=qty,
                price=partial_price,
            )

        # ----------------------------------------------
        # Final Target
        # ----------------------------------------------

        if (
            position.partial_exit_done
            and candle.high >= final_price
        ):

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason="Target 2",
                quantity=position.remaining_quantity,
                price=final_price,
            )

        return ExitDecision(
            ExitAction.HOLD
        )