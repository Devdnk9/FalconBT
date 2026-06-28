"""
FalconBT Settings
"""

from pathlib import Path

# ============================================================
# Project Information
# ============================================================

PROJECT_NAME = "FalconBT"

# ============================================================
# Project Paths
# ============================================================

# config/
CONFIG_DIR = Path(__file__).resolve().parent

# FalconBT/
PROJECT_ROOT = CONFIG_DIR.parent

# ============================================================
# Application Folders
# ============================================================

CACHE_ROOT = PROJECT_ROOT / "cache"

INPUT_DIR = PROJECT_ROOT / "input"

OUTPUT_DIR = PROJECT_ROOT / "output"

LOG_DIR = PROJECT_ROOT / "logs"

REPORT_DIR = PROJECT_ROOT / "reports"

# ============================================================
# Cache Folders
# ============================================================

CACHE_PROVIDER_FOLDERS = {
    "YAHOO": CACHE_ROOT / "YAHOO",
}

# ============================================================
# Trading Defaults
# ============================================================

DEFAULT_INTERVAL = "15m"

DEFAULT_PROVIDER = "YAHOO"


# ============================================================
# Yahoo Finance Downloader
# ============================================================

# Default historical lookback if start date is not supplied
DEFAULT_LOOKBACK_DAYS = 90

# Yahoo request timeout (seconds)
YAHOO_TIMEOUT = 30

# Retry configuration (used in Part 3)
YAHOO_RETRIES = 3
YAHOO_RETRY_DELAY = 2

# Parallel downloads (used in Part 3)
YAHOO_MAX_WORKERS = 8

# Default intervals
DEFAULT_INTRADAY_INTERVAL = "15m"
DEFAULT_DAILY_INTERVAL = "1d"