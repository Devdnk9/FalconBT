"""
FalconBT Partial Profit Exit

Temporary implementation.

Currently reproduces the existing trailing-stop behaviour.
Later this file will implement:

- Initial Stop
- 50% Partial Profit
- Break-even
- Final Target
"""

from __future__ import annotations

from engine.exit.base_exit import (
    BaseExit,
    ExitAction,
    ExitDecision,
)


class PartialProfitExit(BaseExit):

    PARTIAL_TARGET = 3.0
    FINAL_TARGET = 5.0
    PARTIAL_QTY = 50

    """
    Current FalconBT exit strategy.

    This is intentionally identical to the old engine
    until the new partial-profit framework is added.
    """

    def evaluate(
        self,
        position,
        candle,
        *,
        end_of_backtest: bool = False,
    ) -> ExitDecision:

        # End of Backtest
        if end_of_backtest:

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason="End of Backtest",
                quantity=position.remaining_quantity,
                price=candle.close,
            )

        # Update current price
        position.update_price(
            candle.close
        )

        # ---------------------------------------------------------
        # Initial Stop / Break-even Stop
        # ---------------------------------------------------------

        if candle.high >= position.current_stop:

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason=(
                    "Break Even"
                    if position.break_even_active
                    else "Stop Loss"
                ),
                quantity=position.remaining_quantity,
                price=position.current_stop,
            )

        # ---------------------------------------------------------
        # Target 1 (3%)
        # ---------------------------------------------------------
        if not position.partial_exit_done:

            target_price = (
                position.entry_price
                * (
                    1
                    - self.PARTIAL_TARGET / 100
                )
            )

            if candle.low <= target_price:

                quantity = max(
                    1,
                    position.remaining_quantity // 2,
                )

                # Never exit the whole position on Target 1
                if quantity >= position.remaining_quantity:
                    quantity = position.remaining_quantity - 1

                return ExitDecision(
                    action=ExitAction.PARTIAL_EXIT,
                    reason="Target 1",
                    quantity=quantity,
                    price=target_price,
                )
        # ---------------------------------------------------------
        # TARGET 2
        # ---------------------------------------------------------

        if position.partial_exit_done:

            target_price = (
                position.entry_price
                * (
                    1
                    - self.FINAL_TARGET / 100
                )
            )

            if candle.low <= target_price:

                return ExitDecision(
                    action=ExitAction.FULL_EXIT,
                    reason="Target 2",
                    quantity=position.remaining_quantity,
                    price=target_price,
                )

        # ---------------------------------------------------------
        # HOLD
        # ---------------------------------------------------------

        return ExitDecision(
            action=ExitAction.HOLD
        )