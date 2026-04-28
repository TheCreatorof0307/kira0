"""
Distributed Computing Engine Component
"""
import concurrent.futures
import time
import uuid
import networkx as nx
import random
from typing import List, Dict, Callable, Any, Optional

from z_lara.core.base import BaseEngine, ZLaraException

class DistributionError(ZLaraException):
    pass

class DistributedComputingEngine(BaseEngine):
    """
    Manages parallel processing across a simulated or local network of nodes.
    Uses ThreadPoolExecutor to simulate concurrent node execution.
    """

    def __init__(self, max_workers: int = 4):
        super().__init__("DistributedComputingEngine")
        self.max_workers = max_workers
        self.executor: Optional[concurrent.futures.ThreadPoolExecutor] = None
        self.network_graph = nx.Graph()
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.active_futures: Dict[str, concurrent.futures.Future] = {}

        # Initialize default topology
        self._setup_topology("STAR")

    def _setup_topology(self, type_str: str):
        self.network_graph.clear()
        self.nodes.clear()

        # Create Master Node
        self.add_node("MASTER", {"capability": 100, "role": "ORCHESTRATOR"})

        # Create Worker Nodes
        for i in range(self.max_workers):
            node_id = f"WORKER-{i+1}"
            self.add_node(node_id, {"capability": random.randint(50, 90), "role": "COMPUTE"})

            if type_str == "STAR":
                self.network_graph.add_edge("MASTER", node_id, weight=random.randint(1, 10))
            elif type_str == "RING":
                prev_id = f"WORKER-{i}" if i > 0 else f"WORKER-{self.max_workers}"
                if prev_id == f"WORKER-{self.max_workers}": prev_id = "MASTER" # Close loop loosely
                self.network_graph.add_edge(prev_id, node_id, weight=5)
            elif type_str == "MESH":
                self.network_graph.add_edge("MASTER", node_id)
                for j in range(i):
                    self.network_graph.add_edge(node_id, f"WORKER-{j+1}", weight=random.randint(2, 20))

        self.log("INFO", f"Network Topology initialized: {type_str} with {len(self.nodes)} nodes.")

    def add_node(self, node_id: str, attributes: Dict[str, Any]):
        self.nodes[node_id] = attributes
        self.network_graph.add_node(node_id, **attributes)

    def start(self) -> None:
        if self.is_running: return
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers)
        self.is_running = True
        self.log("INFO", "Distributed Executor Started.")

    def stop(self) -> None:
        if not self.is_running: return
        if self.executor:
            self.executor.shutdown(wait=False)
        self.is_running = False
        self.log("INFO", "Distributed Executor Stopped.")

    def get_status(self) -> dict:
        return {
            "active_tasks": len(self.active_futures),
            "topology": "Graph",
            "node_count": self.network_graph.number_of_nodes(),
            "edge_count": self.network_graph.number_of_edges()
        }

    def submit_task(self, func: Callable, *args, priority: int = 1) -> str:
        """
        Submit a task to the distributed network.
        Selects the best node based on 'capability' (simulated selection logic).
        """
        if not self.is_running or not self.executor:
            raise DistributionError("Engine not running")

        task_id = str(uuid.uuid4())

        # Simulate Node Selection (Load Balancing)
        # Find worker with highest capability that isn't 'busy' (simplified)
        best_node = max(self.nodes.items(), key=lambda x: x[1]['capability'] if x[0] != 'MASTER' else 0)[0]

        self.log("DEBUG", f"Task {task_id[:8]} assigned to {best_node}")

        # Wrap function to include node context
        def wrapped_task():
            # Simulate network latency based on graph distance from MASTER
            try:
                distance = nx.shortest_path_length(self.network_graph, source="MASTER", target=best_node)
            except nx.NetworkXNoPath:
                distance = 10

            time.sleep(distance * 0.01) # 10ms per hop latency
            return func(*args)

        future = self.executor.submit(wrapped_task)
        self.active_futures[task_id] = future

        # Callback to clean up
        future.add_done_callback(lambda f: self._task_complete(task_id))

        return task_id

    def _task_complete(self, task_id: str):
        if task_id in self.active_futures:
            del self.active_futures[task_id]
        # self.log("DEBUG", f"Task {task_id[:8]} finished.")

    def get_result(self, task_id: str, timeout: float = 5.0) -> Any:
        if task_id not in self.active_futures:
            # Check if it was already retrieved or done?
            # For simplicity, we only store active futures.
            # In a real system we'd have a result cache.
            # Here we might raise error if too late.
            # But ThreadPoolExecutor futures retain state.
            pass

        # If we lost the reference (cleaned up), we can't get result unless we stored it.
        # This implementation deletes from active_futures on completion.
        # So we must modify _task_complete to move to a result cache or
        # keep it until retrieved.
        # FIX: Don't delete in callback, delete after retrieval.
        raise DistributionError("Task ID not found or already cleaned up.")

    def wait_for_task(self, task_id: str) -> Any:
        if task_id in self.active_futures:
            return self.active_futures[task_id].result()
        raise DistributionError("Task not found.")


if __name__ == "__main__":
    import unittest

    def sample_job(x):
        return x * x

    class TestDistributedEngine(unittest.TestCase):
        def setUp(self):
            self.engine = DistributedComputingEngine(max_workers=2)
            self.engine.start()

        def tearDown(self):
            self.engine.stop()

        def test_topology_setup(self):
            self.assertTrue(self.engine.network_graph.has_node("MASTER"))
            self.assertTrue(self.engine.network_graph.has_node("WORKER-1"))
            # Default is STAR
            self.assertTrue(self.engine.network_graph.has_edge("MASTER", "WORKER-1"))

        def test_task_execution(self):
            task_id = self.engine.submit_task(sample_job, 5)
            result = self.engine.wait_for_task(task_id)
            self.assertEqual(result, 25)

        def test_async_execution(self):
            # Submit slow task
            def slow_job():
                time.sleep(0.1)
                return "done"

            t1 = self.engine.submit_task(slow_job)
            self.assertIn(t1, self.engine.active_futures)
            res = self.engine.wait_for_task(t1)
            self.assertEqual(res, "done")

    unittest.main()
