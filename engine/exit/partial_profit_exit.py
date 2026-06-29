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

        # --------------------------------------------------
        # End of Backtest
        # --------------------------------------------------

        if end_of_backtest:

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason="End of Backtest",
                quantity=position.quantity,
                price=candle.close,
            )

        # --------------------------------------------------
        # Existing trailing-stop behaviour
        # --------------------------------------------------

        position.update_price(
            candle.close
        )

        position.update_trailing_stop()

        if candle.high >= position.current_stop:

            return ExitDecision(
                action=ExitAction.FULL_EXIT,
                reason="Trailing Stop",
                quantity=position.quantity,
                price=position.current_stop,
            )

        return ExitDecision(
            action=ExitAction.HOLD
        )