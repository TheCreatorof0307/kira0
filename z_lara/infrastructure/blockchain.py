"""
Blockchain Data Integrity Component
"""
import hashlib
import json
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

from z_lara.core.base import BaseEngine, ZLaraException

class BlockchainError(ZLaraException):
    pass

@dataclass
class Block:
    index: int
    timestamp: float
    data: Dict[str, Any]
    previous_hash: str
    nonce: int = 0
    hash: str = ""

    def calculate_hash(self) -> str:
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

class BlockchainIntegrityEngine(BaseEngine):
    """
    Maintains a local blockchain to ensure data integrity and provenance.
    """

    def __init__(self, difficulty: int = 2):
        super().__init__("BlockchainIntegrityEngine")
        self.chain: List[Block] = []
        self.difficulty = difficulty
        self.pending_transactions: List[Dict] = []

        self._create_genesis_block()

    def _create_genesis_block(self):
        genesis_block = Block(0, time.time(), {"message": "Genesis Block"}, "0")
        genesis_block.hash = genesis_block.calculate_hash()
        self.chain.append(genesis_block)

    def start(self) -> None:
        self.is_running = True
        self.log("INFO", "Blockchain Engine Started.")

    def stop(self) -> None:
        self.is_running = False
        self.log("INFO", "Blockchain Engine Stopped.")

    def get_status(self) -> dict:
        return {
            "chain_length": len(self.chain),
            "difficulty": self.difficulty,
            "pending_tx": len(self.pending_transactions),
            "is_valid": self.is_chain_valid()
        }

    def add_transaction(self, data: Dict[str, Any]):
        """Add data to pending transactions to be mined."""
        self.pending_transactions.append(data)
        self.log("INFO", "Transaction added to pool.")

    def mine_block(self) -> Optional[Block]:
        """
        Bundles pending transactions into a new block and performs Proof of Work.
        """
        if not self.pending_transactions:
            return None

        last_block = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            data={"transactions": list(self.pending_transactions)}, # Copy
            previous_hash=last_block.hash
        )

        # Proof of Work
        target = "0" * self.difficulty
        while new_block.calculate_hash()[:self.difficulty] != target:
            new_block.nonce += 1

        new_block.hash = new_block.calculate_hash()

        self.chain.append(new_block)
        self.pending_transactions = [] # Clear pool
        self.log("INFO", f"Block #{new_block.index} mined! Hash: {new_block.hash}")
        return new_block

    def is_chain_valid(self) -> bool:
        """
        Verifies the integrity of the entire chain.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]

            if current.hash != current.calculate_hash():
                self.log("ERROR", f"Invalid Hash at Block {i}")
                return False

            if current.previous_hash != previous.hash:
                self.log("ERROR", f"Broken Link at Block {i}")
                return False

        return True

    def get_latest_block(self) -> Block:
        return self.chain[-1]

if __name__ == "__main__":
    import unittest

    class TestBlockchain(unittest.TestCase):
        def setUp(self):
            self.bc = BlockchainIntegrityEngine(difficulty=1) # Low difficulty for tests
            self.bc.start()

        def test_genesis(self):
            self.assertEqual(len(self.bc.chain), 1)
            self.assertEqual(self.bc.chain[0].data['message'], "Genesis Block")

        def test_mining(self):
            self.bc.add_transaction({"sender": "A", "receiver": "B", "amount": 10})
            block = self.bc.mine_block()

            self.assertIsNotNone(block)
            self.assertEqual(block.index, 1)
            self.assertEqual(len(self.bc.chain), 2)
            self.assertEqual(block.previous_hash, self.bc.chain[0].hash)
            # Verify PoW
            self.assertTrue(block.hash.startswith("0"))

        def test_integrity(self):
            self.bc.add_transaction({"data": "test"})
            self.bc.mine_block()

            self.assertTrue(self.bc.is_chain_valid())

            # Tamper
            self.bc.chain[1].data['transactions'][0]['data'] = "hacked"

            # Hash won't match anymore
            self.assertFalse(self.bc.is_chain_valid())

    unittest.main()
