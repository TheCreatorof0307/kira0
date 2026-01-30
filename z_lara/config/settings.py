"""
Z Lara System Settings
"""
import os
import logging

# Base Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
LOG_DIR = os.path.join(BASE_DIR, 'logs')

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# System Configuration
SYSTEM_NAME = "Z Lara Data and Intelligence Systems"
VERSION = "2.0.0-Hybrid"

# Logging Configuration
LOG_LEVEL = logging.INFO
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = os.path.join(LOG_DIR, 'zlara_system.log')

# Database
DB_PATH = os.path.join(DATA_DIR, 'zlara.db')

# Performance
MAX_THREADS = 128
DEFAULT_QUANTUM_DEPTH = 10
ENCRYPTION_LEVEL = 'AES-256'

# Orchestration
ORCHESTRATION_INTERVAL_SECONDS = 2.0
COOLING_UPDATE_INTERVAL_SECONDS = 1.0

# Geo
DEFAULT_REGION = 'US-VA'
