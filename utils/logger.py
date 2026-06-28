"""
FalconBT Logger

Provides a centralized logger for the entire application.

Features
--------
- Console logging
- File logging
- Automatic log directory creation
- Timestamped log files
- Reusable across all modules
"""

from pathlib import Path
from datetime import datetime
import logging

from config.settings import LOG_DIR, PROJECT_NAME


def get_logger(name: str = PROJECT_NAME) -> logging.Logger:
    """
    Create and return a configured logger.

    Parameters
    ----------
    name : str
        Name of the logger.

    Returns
    -------
    logging.Logger
    """

    logger = logging.getLogger(name)

    # Prevent duplicate handlers
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    # Create log directory if needed
    Path(LOG_DIR).mkdir(parents=True, exist_ok=True)

    log_filename = datetime.now().strftime("%Y-%m-%d") + ".log"

    log_file = LOG_DIR / log_filename

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # --------------------------
    # File Handler
    # --------------------------

    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)

    # --------------------------
    # Console Handler
    # --------------------------

    console_handler = logging.StreamHandler()

    console_handler.setFormatter(formatter)

    logger.addHandler(console_handler)

    return logger