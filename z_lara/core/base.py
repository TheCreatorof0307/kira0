"""
Base Classes and Interfaces for Z Lara Core
"""
import logging
import sys
from abc import ABC, abstractmethod
from typing import Optional, Any

from z_lara.config import settings

class ZLaraException(Exception):
    """Base exception for Z Lara System."""
    pass

class ConfigurationError(ZLaraException):
    """Raised when there is a configuration issue."""
    pass

class OrchestrationError(ZLaraException):
    """Raised when the orchestration loop fails."""
    pass

class TaskError(ZLaraException):
    """Raised when a task fails."""
    pass

class Logger:
    """
    Centralized logging wrapper ensuring consistent format and destination.
    """
    _instance = None
    _logger: logging.Logger

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self._logger = logging.getLogger(settings.SYSTEM_NAME)
        self._logger.setLevel(settings.LOG_LEVEL)

        # Avoid adding handlers multiple times
        if not self._logger.handlers:
            # File Handler
            file_handler = logging.FileHandler(settings.LOG_FILE)
            file_formatter = logging.Formatter(settings.LOG_FORMAT)
            file_handler.setFormatter(file_formatter)
            self._logger.addHandler(file_handler)

            # Console Handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_formatter = logging.Formatter(settings.LOG_FORMAT)
            console_handler.setFormatter(console_formatter)
            self._logger.addHandler(console_handler)

    @classmethod
    def get_logger(cls) -> logging.Logger:
        if cls._instance is None:
            cls()
        return cls._instance._logger # type: ignore

    def info(self, component: str, message: str):
        self._logger.info(f"[{component}] {message}")

    def error(self, component: str, message: str):
        self._logger.error(f"[{component}] {message}")

    def warn(self, component: str, message: str):
        self._logger.warning(f"[{component}] {message}")

    def debug(self, component: str, message: str):
        self._logger.debug(f"[{component}] {message}")


class BaseEngine(ABC):
    """
    Abstract Base Class for all Engines in the system.
    Enforces start/stop lifecycle and status reporting.
    """

    def __init__(self, name: str):
        self.name = name
        self.logger = Logger()
        self.is_running = False

    @abstractmethod
    def start(self) -> None:
        """Start the engine's main loop or services."""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop the engine's main loop or services."""
        pass

    @abstractmethod
    def get_status(self) -> dict:
        """Return the current status and metrics of the engine."""
        pass

    def log(self, level: str, message: str):
        """Helper to log messages tagged with this engine's name."""
        if level.upper() == 'INFO':
            self.logger.info(self.name, message)
        elif level.upper() == 'ERROR':
            self.logger.error(self.name, message)
        elif level.upper() == 'WARN':
            self.logger.warn(self.name, message)
        elif level.upper() == 'DEBUG':
            self.logger.debug(self.name, message)
