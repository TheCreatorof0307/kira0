"""
Distributed Data Infrastructure Component.

Handles persistence for structured (SQLite) and unstructured (JSON/File) data.
Implements a polyglot persistence strategy.
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from config.settings import Settings
from config.logger import setup_logger

logger = setup_logger(__name__)

class StructuredStore:
    """
    Manages structured data storage using SQLite.
    """

    def __init__(self, db_path: Path = Settings.DISTRIBUTED_DB):
        """
        Initialize the SQLite connection.

        Args:
            db_path (Path): Path to the SQLite database file.
        """
        self.db_path = db_path
        self._initialize_db()

    def _initialize_db(self):
        """Create necessary tables if they don't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Metadata table for tracking datasets
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS metadata (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        key TEXT UNIQUE NOT NULL,
                        value TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
            logger.info(f"StructuredStore initialized at {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize StructuredStore: {e}")
            raise

    def store_metadata(self, key: str, value: str):
        """
        Store key-value metadata.

        Args:
            key (str): Unique identifier.
            value (str): Data value.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO metadata (key, value) VALUES (?, ?)",
                    (key, value)
                )
                conn.commit()
            logger.debug(f"Stored metadata: {key}={value}")
        except sqlite3.Error as e:
            logger.error(f"Error storing metadata: {e}")

    def get_metadata(self, key: str) -> Optional[str]:
        """
        Retrieve metadata by key.

        Args:
            key (str): The identifier to look up.

        Returns:
            Optional[str]: The value if found, else None.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT value FROM metadata WHERE key = ?", (key,))
                result = cursor.fetchone()
                return result[0] if result else None
        except sqlite3.Error as e:
            logger.error(f"Error retrieving metadata: {e}")
            return None


class UnstructuredStore:
    """
    Manages unstructured data storage (Data Lake simulation).
    Stores data as JSON files on the filesystem.
    """

    def __init__(self, base_dir: Path = Settings.DATA_DIR):
        """
        Initialize the storage directory.

        Args:
            base_dir (Path): Root directory for data storage.
        """
        self.base_dir = base_dir / "lake"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"UnstructuredStore initialized at {self.base_dir}")

    def store_document(self, doc_id: str, content: Dict[str, Any]):
        """
        Save a document as a JSON file.

        Args:
            doc_id (str): Unique document identifier.
            content (Dict[str, Any]): The content to store.
        """
        file_path = self.base_dir / f"{doc_id}.json"
        try:
            with open(file_path, 'w') as f:
                json.dump(content, f, indent=2)
            logger.info(f" stored document {doc_id}")
        except IOError as e:
            logger.error(f"Failed to store document {doc_id}: {e}")

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a document.

        Args:
            doc_id (str): Document identifier.

        Returns:
            Optional[Dict[str, Any]]: The document content or None.
        """
        file_path = self.base_dir / f"{doc_id}.json"
        if not file_path.exists():
            return None

        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except IOError as e:
            logger.error(f"Failed to read document {doc_id}: {e}")
            return None

if __name__ == "__main__":
    # Unit Tests
    print("Running Distributed Infrastructure Tests...")

    # Test Structured
    s_store = StructuredStore()
    s_store.store_metadata("test_key", "test_value")
    retrieved = s_store.get_metadata("test_key")
    assert retrieved == "test_value", f"Expected 'test_value', got {retrieved}"
    print("StructuredStore: PASS")

    # Test Unstructured
    u_store = UnstructuredStore()
    doc = {"title": "Test Doc", "body": "This is content."}
    u_store.store_document("doc_001", doc)
    loaded_doc = u_store.get_document("doc_001")
    assert loaded_doc["title"] == "Test Doc", "Document content mismatch"
    print("UnstructuredStore: PASS")
