"""
Centralized logging configuration.

Provides a unified logger for all modules to ensure consistent formatting and
log levels.
"""

import logging
import sys
from pathlib import Path

# Try to import Settings, but handle case where run as script
try:
    from config.settings import Settings
except ImportError:
    # Fallback for standalone tests
    from settings import Settings

def setup_logger(name: str) -> logging.Logger:
    """
    Configures and returns a logger instance.

    Args:
        name (str): Name of the logger, typically __name__.

    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(name)

    # Check if logger already has handlers to prevent duplicates
    if logger.hasHandlers():
        return logger

    logger.setLevel(getattr(logging, Settings.LOG_LEVEL, logging.INFO))

    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Console Handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # File Handler
    try:
        fh = logging.FileHandler(Settings.LOG_FILE)
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    except Exception as e:
        print(f"Warning: Could not set up file logging: {e}")

    return logger

if __name__ == "__main__":
    # Test logging setup
    test_logger = setup_logger("test_logger")
    test_logger.info("This is an info message.")
    test_logger.warning("This is a warning message.")
    test_logger.error("This is an error message.")
    print("Logging setup test complete.")
