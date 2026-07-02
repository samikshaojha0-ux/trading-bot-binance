"""
Central logging configuration for the trading bot.

All API requests, responses, and errors are written to a rotating log
file (trading_bot.log) as well as the console, so that every order
placement leaves a traceable audit trail.
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "trading_bot.log"


def get_logger(name: str = "trading_bot") -> logging.Logger:
    """Return a configured logger shared across the application.

    Uses a module-level flag on the root 'trading_bot' logger to make sure
    handlers are only attached once, even if get_logger() is called
    multiple times (e.g. from client.py and cli.py).
    """
    base_logger = logging.getLogger("trading_bot")

    if not base_logger.handlers:
        base_logger.setLevel(logging.DEBUG)

        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Rotating file handler: keeps logs from growing unbounded,
        # 2MB per file, 3 backups kept.
        file_handler = RotatingFileHandler(
            LOG_FILE, maxBytes=2_000_000, backupCount=3, encoding="utf-8"
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)

        # Console handler: only INFO and above, so the CLI stays readable.
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)

        base_logger.addHandler(file_handler)
        base_logger.addHandler(console_handler)

    # Return a child logger so log lines are tagged with the calling module.
    return base_logger.getChild(name) if name != "trading_bot" else base_logger
