"""
Visualization Infrastructure Component.

Provides utilities for generating data visualizations.
Currently supports text-based plotting for CLI and JSON export for external tools.
"""

import json
import logging
from typing import List, Dict, Any, Union
from config.settings import Settings
from config.logger import setup_logger

logger = setup_logger(__name__)

class Visualizer:
    """
    Handles data visualization tasks.
    """

    @staticmethod
    def plot_ascii_bar(data: Dict[str, float], title: str = "Chart"):
        """
        Generate a simple ASCII bar chart.

        Args:
            data (Dict[str, float]): Label -> Value mapping.
            title (str): Chart title.
        """
        print(f"\n--- {title} ---")
        max_val = max(data.values()) if data else 1
        scale = 50 / max_val if max_val > 0 else 1

        for label, value in data.items():
            bar_len = int(value * scale)
            bar = '#' * bar_len
            print(f"{label.ljust(15)} | {bar} ({value:.2f})")
        print("----------------\n")

    @staticmethod
    def export_chart_data(data: Dict[str, Any], filename: str):
        """
        Export chart data to JSON for frontend rendering.

        Args:
            data (Dict[str, Any]): Chart data structure.
            filename (str): Output filename.
        """
        path = Settings.DATA_DIR / f"{filename}.json"
        try:
            with open(path, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Chart data exported to {path}")
        except IOError as e:
            logger.error(f"Failed to export chart data: {e}")

if __name__ == "__main__":
    # Unit Tests
    print("Running Visualization Tests...")
    Settings.ensure_dirs()

    test_data = {"Model A": 0.85, "Model B": 0.92, "Model C": 0.78}
    Visualizer.plot_ascii_bar(test_data, "Model Accuracy Comparison")

    Visualizer.export_chart_data(test_data, "test_chart")
    assert (Settings.DATA_DIR / "test_chart.json").exists()

    print("Visualizer: PASS")
