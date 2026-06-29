"""
FalconBT Base Exit Strategy

Base classes and shared types for all exit strategies.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto


# ==========================================================
# Exit Action
# ==========================================================

class ExitAction(Enum):
    """
    Actions an exit strategy can request.
    """

    HOLD = auto()

    PARTIAL_EXIT = auto()

    FULL_EXIT = auto()


# ==========================================================
# Exit Decision
# ==========================================================

@dataclass(slots=True)
class ExitDecision:
    """
    Decision returned by an exit strategy.
    """

    action: ExitAction

    reason: str = ""

    quantity: int = 0

    price: float = 0.0


# ==========================================================
# Base Exit Strategy
# ==========================================================

class BaseExit(ABC):
    """
    Base class for all FalconBT exit strategies.
    """

    @abstractmethod
    def evaluate(
        self,
        position,
        candle,
        *,
        end_of_backtest: bool = False,
    ) -> ExitDecision:
        """
        Evaluate a single candle.

        Returns
        -------
        ExitDecision
        """

        ...