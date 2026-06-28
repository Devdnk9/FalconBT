"""
FalconBT Enums

Contains all enumerations used across the application.

Using Enums avoids magic strings and improves readability,
type safety, and IDE auto-completion.
"""

from enum import Enum


class TradeSide(Enum):
    """Trade Direction."""

    BUY = "BUY"
    SELL = "SELL"


class PositionStatus(Enum):
    """Position lifecycle."""
    WAITING = "WAITING"
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class SignalStatus(Enum):
    """Signal processing state."""

    PENDING = "PENDING"
    EXECUTED = "EXECUTED"
    REJECTED = "REJECTED"


class ExitReason(Enum):
    """Reason a trade exited."""

    STOP_LOSS = "STOP_LOSS"
    TRAILING_STOP = "TRAILING_STOP"
    TARGET = "TARGET"
    END_OF_DATA = "END_OF_DATA"
    MANUAL = "MANUAL"


class OrderType(Enum):
    """Supported order types."""

    MARKET = "MARKET"
    LIMIT = "LIMIT"

class StrategyType(Enum):
    """Strategy direction."""

    BUY = "BUY"

    SELL = "SELL"

    LONG_SHORT = "LONG_SHORT"


class InstrumentType(Enum):
    """Tradable instrument."""

    EQUITY = "EQUITY"

    FUTURES = "FUTURES"

    OPTIONS = "OPTIONS"

    ETF = "ETF"

    
class Market(Enum):
    """Supported exchanges."""

    NSE = "NSE"
    BSE = "BSE"


class DataInterval(Enum):
    """Supported candle intervals."""

    MINUTE_1 = "1m"
    MINUTE_5 = "5m"
    MINUTE_15 = "15m"
    MINUTE_30 = "30m"
    HOUR_1 = "1h"
    DAY_1 = "1d"


class CacheFormat(Enum):
    """Supported cache formats."""

    PARQUET = "parquet"
    CSV = "csv"


class LogLevel(Enum):
    """Application log levels."""

    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    DEBUG = "DEBUG"

class TimeFrame(Enum):
    MINUTE_5 = "5m"
    MINUTE_15 = "15m"
    HOUR_1 = "1h"
    DAY_1 = "1d"


class SignalSource(Enum):
    CSV = "CSV"
    CHARTINK = "CHARTINK"
    TRADINGVIEW = "TRADINGVIEW"
    MANUAL = "MANUAL"
    API = "API"

class PriceType(Enum):
    """OHLC price type."""

    OPEN = "OPEN"
    HIGH = "HIGH"
    LOW = "LOW"
    CLOSE = "CLOSE"


class MarketSession(Enum):
    """Trading session."""

    PREMARKET = "PREMARKET"
    REGULAR = "REGULAR"
    POSTMARKET = "POSTMARKET"


class DataProvider(Enum):
    """Market data provider."""

    YAHOO = "YAHOO"
    NSE = "NSE"
    BROKER = "BROKER"