"""
Blockchain Ledger Component.

Implements a secure ledger for recording model updates and data integrity
hashes, ensuring traceability and auditability.
"""

import hashlib
import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, List
from config.settings import Settings
from config.logger import setup_logger

logger = setup_logger(__name__)

class Ledger:
    """
    A simple blockchain-inspired ledger for data integrity.

    Each block contains a transaction (e.g., model update metadata) and a hash
    linking it to the previous block.
    """

    def __init__(self, ledger_file: Path = Settings.LEDGER_FILE):
        """
        Initialize the ledger.

        Args:
            ledger_file (Path): Path to the ledger JSON file.
        """
        self.ledger_file = ledger_file
        self.chain: List[Dict[str, Any]] = []
        self._load_chain()

    def _load_chain(self):
        """Load the blockchain from disk or create genesis block."""
        if self.ledger_file.exists():
            try:
                with open(self.ledger_file, 'r') as f:
                    self.chain = json.load(f)
                logger.info(f"Loaded blockchain with {len(self.chain)} blocks.")
            except (IOError, json.JSONDecodeError) as e:
                logger.warning(f"Could not load existing ledger: {e}. Starting fresh.")
                self._create_genesis_block()
        else:
            self._create_genesis_block()

    def _create_genesis_block(self):
        """Create the initial block."""
        genesis_block = {
            "index": 0,
            "timestamp": time.time(),
            "data": "Genesis Block",
            "previous_hash": "0",
            "hash": self._calculate_hash(0, time.time(), "Genesis Block", "0")
        }
        self.chain = [genesis_block]
        self._save_chain()

    def _calculate_hash(self, index: int, timestamp: float, data: Any, previous_hash: str) -> str:
        """
        Create a SHA-256 hash of the block content.

        Args:
            index (int): Block index.
            timestamp (float): Creation time.
            data (Any): Transaction data.
            previous_hash (str): Hash of the previous block.

        Returns:
            str: Hex digest of the hash.
        """
        block_string = json.dumps({
            "index": index,
            "timestamp": timestamp,
            "data": data,
            "previous_hash": previous_hash
        }, sort_keys=True).encode()

        return hashlib.sha256(block_string).hexdigest()

    def add_transaction(self, data: Any) -> Dict[str, Any]:
        """
        Add a new block to the chain.

        Args:
            data (Any): Information to record (e.g., model metrics).

        Returns:
            Dict[str, Any]: The newly created block.
        """
        last_block = self.chain[-1]
        new_index = last_block["index"] + 1
        timestamp = time.time()
        previous_hash = last_block["hash"]

        new_hash = self._calculate_hash(new_index, timestamp, data, previous_hash)

        new_block = {
            "index": new_index,
            "timestamp": timestamp,
            "data": data,
            "previous_hash": previous_hash,
            "hash": new_hash
        }

        self.chain.append(new_block)
        self._save_chain()
        logger.info(f"Block {new_index} added to ledger.")
        return new_block

    def _save_chain(self):
        """Persist the chain to disk."""
        try:
            with open(self.ledger_file, 'w') as f:
                json.dump(self.chain, f, indent=2)
        except IOError as e:
            logger.error(f"Failed to save ledger: {e}")

    def validate_integrity(self) -> bool:
        """
        Verify the blockchain's integrity.

        Returns:
            bool: True if valid, False if tampered.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]

            # Check previous hash link
            if current["previous_hash"] != previous["hash"]:
                logger.error(f"Integrity Error: Block {i} previous_hash mismatch.")
                return False

            # Check current hash recalculation
            recalc_hash = self._calculate_hash(
                current["index"],
                current["timestamp"],
                current["data"],
                current["previous_hash"]
            )

            if current["hash"] != recalc_hash:
                logger.error(f"Integrity Error: Block {i} hash invalid.")
                return False

        return True

if __name__ == "__main__":
    # Unit Tests
    print("Running Blockchain Ledger Tests...")

    # Setup test ledger
    test_ledger_path = Path("test_ledger.json")
    if test_ledger_path.exists():
        test_ledger_path.unlink()

    ledger = Ledger(ledger_file=test_ledger_path)

    # Add blocks
    ledger.add_transaction({"action": "model_update", "version": "1.0"})
    ledger.add_transaction({"action": "data_ingest", "count": 100})

    # Validate
    assert len(ledger.chain) == 3  # Genesis + 2
    assert ledger.validate_integrity() is True
    print("Blockchain Integrity: PASS")

    # Test Tampering
    # Simulate an attack
    tampered_chain = ledger.chain
    tampered_chain[1]["data"] = "hacked"
    with open(test_ledger_path, 'w') as f:
        json.dump(tampered_chain, f)

    # Reload and check
    compromised_ledger = Ledger(ledger_file=test_ledger_path)
    assert compromised_ledger.validate_integrity() is False
    print("Tamper Detection: PASS")

    # Cleanup
    if test_ledger_path.exists():
        test_ledger_path.unlink()
