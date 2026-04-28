"""
Adaptive Engine Component.

Monitors system performance metrics (e.g., model accuracy) and triggers
adaptive behaviors (retraining, parameter tuning) when thresholds are breached.
"""

import logging
from collections import deque
from typing import List
from config.settings import Settings
from config.logger import setup_logger

logger = setup_logger(__name__)

class AdaptiveManager:
    """
    Manages the self-improvement loop of the system.
    """

    def __init__(self, window_size: int = 20):
        """
        Initialize performance tracker.

        Args:
            window_size (int): Number of recent metrics to consider.
        """
        self.performance_window: deque[float] = deque(maxlen=window_size)
        self.threshold = Settings.ADAPTIVE_ACCURACY_THRESHOLD
        self.retraining_triggered = False

    def record_metric(self, accuracy: float):
        """
        Record a performance metric.

        Args:
            accuracy (float): Model accuracy (0.0 to 1.0).
        """
        self.performance_window.append(accuracy)
        avg_perf = self.get_average_performance()
        logger.debug(f"Current Average Performance: {avg_perf:.4f}")

    def get_average_performance(self) -> float:
        """Calculate average accuracy over the window."""
        if not self.performance_window:
            return 1.0 # Assume perfect until proven otherwise
        return sum(self.performance_window) / len(self.performance_window)

    def check_adaptation_needed(self) -> bool:
        """
        Determine if the system needs to adapt (retrain).

        Returns:
            bool: True if performance is below threshold.
        """
        avg_perf = self.get_average_performance()

        if avg_perf < self.threshold:
            if not self.retraining_triggered:
                logger.warning(f"Performance dip detected ({avg_perf:.4f} < {self.threshold}). Triggering adaptation.")
                self.retraining_triggered = True # Prevent spamming
                return True
        else:
            # Reset trigger if performance recovers
            if self.retraining_triggered and avg_perf >= self.threshold:
                logger.info("Performance recovered. Resetting adaptation trigger.")
                self.retraining_triggered = False

        return False

    def reset(self):
        """Clear metrics after retraining."""
        self.performance_window.clear()
        self.retraining_triggered = False
        logger.info("AdaptiveManager reset.")

if __name__ == "__main__":
    # Unit Tests
    print("Running Adaptive Manager Tests...")

    manager = AdaptiveManager(window_size=5)

    # Simulate good performance
    for _ in range(5):
        manager.record_metric(0.95)
    assert manager.check_adaptation_needed() is False

    # Simulate bad performance
    for _ in range(5):
        manager.record_metric(0.60)

    assert manager.check_adaptation_needed() is True
    print("AdaptiveManager: PASS")
