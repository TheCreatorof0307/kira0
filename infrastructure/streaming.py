"""
Streaming Data Ingestion Component.

Handles real-time data flow, categorizing incoming streams as structured or
unstructured and routing them to the appropriate storage backend.
Records all ingestion events on the blockchain ledger for auditability.
"""

import json
import logging
import uuid
from typing import Any, Dict, Optional, Union
from config.settings import Settings
from config.logger import setup_logger
from infrastructure.distributed import StructuredStore, UnstructuredStore
from infrastructure.blockchain import Ledger

logger = setup_logger(__name__)

class DataIngestionPipeline:
    """
    Orchestrates the flow of data from external sources into the Z-Lara system.
    """

    def __init__(self):
        """Initialize storage backends and ledger."""
        self.structured_store = StructuredStore()
        self.unstructured_store = UnstructuredStore()
        self.ledger = Ledger()

    def ingest(self, data: Union[Dict[str, Any], str], source: str = "unknown") -> str:
        """
        Process incoming data.

        Args:
            data (Union[Dict[str, Any], str]): The raw data payload.
            source (str): Origin of the data stream.

        Returns:
            str: The ID of the stored record.
        """
        ingest_id = str(uuid.uuid4())

        try:
            # Determine type and route
            if isinstance(data, dict):
                # Check for specific "type" flag or assume structured if small
                if "content" in data and len(str(data["content"])) > 1000:
                   # Large content -> Unstructured Data Lake
                   self.unstructured_store.store_document(ingest_id, data)
                   storage_type = "unstructured"
                else:
                   # Metadata/Small Config -> Structured DB
                   self.structured_store.store_metadata(ingest_id, json.dumps(data))
                   storage_type = "structured"

            else:
                # String data -> Unstructured text
                doc = {"content": str(data), "source": source}
                self.unstructured_store.store_document(ingest_id, doc)
                storage_type = "unstructured"

            # Record on Ledger
            ledger_entry = {
                "action": "ingest",
                "id": ingest_id,
                "source": source,
                "type": storage_type,
                "status": "success"
            }
            self.ledger.add_transaction(ledger_entry)

            logger.info(f"Ingested data {ingest_id} into {storage_type} storage.")
            return ingest_id

        except Exception as e:
            logger.error(f"Ingestion failed for {ingest_id}: {e}")
            # Log failure on ledger
            self.ledger.add_transaction({
                "action": "ingest",
                "id": ingest_id,
                "error": str(e),
                "status": "failed"
            })
            raise

if __name__ == "__main__":
    # Unit Tests
    print("Running Data Ingestion Tests...")

    pipeline = DataIngestionPipeline()

    # Test Structured Ingestion
    struct_data = {"sensor_id": 1, "temp": 25.5}
    s_id = pipeline.ingest(struct_data, source="sensor_network")
    assert s_id is not None
    print(f"Structured Ingest ID: {s_id}")

    # Verify in DB
    retrieved = pipeline.structured_store.get_metadata(s_id)
    assert json.loads(retrieved)["sensor_id"] == 1

    # Test Unstructured Ingestion
    text_data = "This is a raw text stream from a news feed."
    u_id = pipeline.ingest(text_data, source="rss_feed")
    assert u_id is not None
    print(f"Unstructured Ingest ID: {u_id}")

    # Verify in File
    doc = pipeline.unstructured_store.get_document(u_id)
    assert doc["content"] == text_data

    print("DataIngestionPipeline: PASS")
