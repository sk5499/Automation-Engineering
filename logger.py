"""
Centralized logging factory.
Each module/test gets its own named logger that writes to both
the console and a rotating file under logs/.
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from utils.config import config


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger.  Calling this multiple times with the same
    *name* returns the same logger instance (standard Python behaviour),
    so it is safe to call at module level.
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ── Console handler ────────────────────────────────────────────────────────
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # ── File handler (rotating, 5 MB × 3 backups) ──────────────────────────────
    os.makedirs(config.LOG_DIR, exist_ok=True)
    log_file = os.path.join(config.LOG_DIR, "test_run.log")
    fh = RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=3)
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger
