"""
Edge Computing Infrastructure Component.

Manages device processing capabilities, intelligently routing tasks between
local (Edge) execution and centralized (Cloud/Core) processing based on
complexity and resource constraints.
"""

import logging
from typing import Dict, Any, Literal
from config.settings import Settings
from config.logger import setup_logger

logger = setup_logger(__name__)

class EdgeManager:
    """
    Simulates an edge computing gateway.
    """

    def __init__(self, complexity_threshold: int = 50):
        """
        Initialize routing logic.

        Args:
            complexity_threshold (int): Max complexity score for local processing.
        """
        self.threshold = complexity_threshold
        self.local_queue = []
        self.cloud_queue = []

    def route_task(self, task: Dict[str, Any]) -> Literal["local", "cloud"]:
        """
        Determine execution location for a task.

        Args:
            task (Dict[str, Any]): Task metadata. Must contain 'complexity'.

        Returns:
            Literal["local", "cloud"]: Designated execution environment.
        """
        complexity = task.get("complexity", 100) # Default to high complexity if unknown

        if Settings.ENABLE_EDGE_PROCESSING and complexity <= self.threshold:
            logger.info(f"Task {task.get('id', 'unknown')} routed to EDGE (Complexity: {complexity})")
            self.local_queue.append(task)
            return "local"
        else:
            logger.info(f"Task {task.get('id', 'unknown')} routed to CLOUD (Complexity: {complexity})")
            self.cloud_queue.append(task)
            return "cloud"

    def process_queue(self):
        """Simulate processing of queued tasks."""
        processed_count = 0
        while self.local_queue:
            task = self.local_queue.pop(0)
            # Simulate work
            logger.debug(f"Processing task {task.get('id')} locally...")
            processed_count += 1

        logger.info(f"Edge Queue Cleared: {processed_count} tasks processed.")
        # Cloud queue is assumed to be handled by Core Engine

if __name__ == "__main__":
    # Unit Tests
    print("Running Edge Manager Tests...")

    manager = EdgeManager(complexity_threshold=50)

    # Test Local Routing
    task_easy = {"id": "t1", "complexity": 30}
    decision = manager.route_task(task_easy)
    assert decision == "local"
    assert len(manager.local_queue) == 1

    # Test Cloud Routing
    task_hard = {"id": "t2", "complexity": 80}
    decision = manager.route_task(task_hard)
    assert decision == "cloud"
    assert len(manager.cloud_queue) == 1

    # Process
    manager.process_queue()
    assert len(manager.local_queue) == 0

    print("EdgeManager: PASS")
