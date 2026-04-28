"""
Edge Computing Manager Component
"""
import random
import time
from typing import Dict, Any, List

from z_lara.core.base import BaseEngine, ZLaraException

class EdgeError(ZLaraException):
    pass

class EdgeComputingManager(BaseEngine):
    """
    Manages edge nodes, routing tasks to the nearest/most capable node.
    Simulates geographic distribution and latency.
    """

    def __init__(self):
        super().__init__("EdgeComputingManager")
        self.edge_nodes: Dict[str, Dict[str, Any]] = {}
        self._initialize_nodes()

    def _initialize_nodes(self):
        regions = ['US-EAST', 'US-WEST', 'EU-CENTRAL', 'ASIA-PACIFIC']
        for i in range(10):
            node_id = f"EDGE-{i:02d}"
            self.edge_nodes[node_id] = {
                "region": random.choice(regions),
                "status": "ONLINE",
                "load": random.randint(0, 50),
                "latency_ms": random.randint(5, 50)
            }

    def start(self) -> None:
        self.is_running = True
        self.log("INFO", "Edge Manager Started.")

    def stop(self) -> None:
        self.is_running = False
        self.log("INFO", "Edge Manager Stopped.")

    def get_status(self) -> dict:
        online_count = sum(1 for n in self.edge_nodes.values() if n['status'] == 'ONLINE')
        return {
            "total_nodes": len(self.edge_nodes),
            "online_nodes": online_count,
            "avg_latency": sum(n['latency_ms'] for n in self.edge_nodes.values()) / len(self.edge_nodes)
        }

    def process_request(self, data: Any, source_region: str) -> Dict[str, Any]:
        """
        Route request to best edge node based on region and load.
        """
        if not self.is_running:
            raise EdgeError("Edge Manager is off.")

        # Find nodes in region
        candidates = [
            (id, n) for id, n in self.edge_nodes.items()
            if n['region'] == source_region and n['status'] == 'ONLINE'
        ]

        # Fallback to any node if none in region
        if not candidates:
            candidates = [(id, n) for id, n in self.edge_nodes.items() if n['status'] == 'ONLINE']

        if not candidates:
            raise EdgeError("No available edge nodes.")

        # Select lowest load
        node_id, node = min(candidates, key=lambda x: x[1]['load'])

        # Simulate Processing
        node['load'] += 5
        self.log("DEBUG", f"Request routed to {node_id} in {node['region']}")

        return {
            "processed_by": node_id,
            "latency": node['latency_ms'],
            "result": "PROCESSED_OK"
        }

    def sync_offline_data(self, data_batch: List[Any]):
        """Simulate syncing data accumulated while offline."""
        self.log("INFO", f"Syncing {len(data_batch)} items from offline storage.")
        time.sleep(0.5) # Simulate upload
        return True

if __name__ == "__main__":
    import unittest

    class TestEdgeManager(unittest.TestCase):
        def setUp(self):
            self.mgr = EdgeComputingManager()
            self.mgr.start()

        def test_routing(self):
            # Force a node in US-EAST
            self.mgr.edge_nodes["TEST-NODE"] = {"region": "US-EAST", "status": "ONLINE", "load": 0, "latency_ms": 10}

            res = self.mgr.process_request("data", "US-EAST")
            self.assertIn("processed_by", res)
            self.assertEqual(res['result'], "PROCESSED_OK")

        def test_fallback(self):
            # No nodes in ANTA
            res = self.mgr.process_request("data", "ANTARCTICA")
            self.assertIn("processed_by", res)

    unittest.main()
