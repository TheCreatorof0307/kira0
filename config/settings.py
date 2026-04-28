"""
Configuration settings for the Z-Lara System.

This module defines all constants and configuration parameters used across the
infrastructure, including logging levels, data storage paths, and adaptive
thresholds.
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

class Settings:
    """Global configuration settings."""

    # Project Info
    PROJECT_NAME = "Z-Lara"
    VERSION = "1.0.0"

    # Logging
    LOG_LEVEL = "INFO"
    LOG_FILE = BASE_DIR / "z_lara.log"

    # Storage Paths
    DATA_DIR = BASE_DIR / "data"
    MODELS_DIR = DATA_DIR / "models"
    LEDGER_FILE = DATA_DIR / "blockchain_ledger.json"
    DISTRIBUTED_DB = DATA_DIR / "distributed_storage.db"

    # Adaptive Thresholds
    ADAPTIVE_ACCURACY_THRESHOLD = 0.85
    RETRAINING_BATCH_SIZE = 100

    # Feature Flags
    ENABLE_QUANTUM_SIMULATION = True
    ENABLE_EDGE_PROCESSING = True

    # Security
    ALLOWED_MODEL_FORMATS = ["onnx"]

    @classmethod
    def ensure_dirs(cls):
        """Ensure critical directories exist."""
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.MODELS_DIR.mkdir(exist_ok=True)

if __name__ == "__main__":
    # Simple verification test
    print(f"Project: {Settings.PROJECT_NAME}")
    print(f"Base Dir: {BASE_DIR}")
    Settings.ensure_dirs()
    assert Settings.DATA_DIR.exists()
    print("Settings loaded and directories verified.")
