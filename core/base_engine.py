"""
Base Engine Component.

Defines the abstract base class for all engine implementations within the Z-Lara system.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseEngine(ABC):
    """Abstract base class for Z-Lara Engines."""

    @abstractmethod
    def process_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a generic request.

        Args:
            request (Dict[str, Any]): The input request payload.

        Returns:
            Dict[str, Any]: The processing result.
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """
        Check if the engine is operational.

        Returns:
            bool: True if healthy.
        """
        pass
