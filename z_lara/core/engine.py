"""
ZLara Core Engine Implementation
"""
import time
import uuid
import threading
import random
import math
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict

from z_lara.core.base import BaseEngine, ZLaraException
from z_lara.config.modality_config import ModalityType, MODALITY_CONFIGS
from z_lara.config import settings

# --- Data Structures ---

@dataclass
class SystemMetrics:
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    quantum_coherence: float = 100.0
    network_latency: float = 0.0
    active_nodes: int = 0
    storage_usage_tb: float = 0.0
    request_rate: int = 0
    security_threat_level: str = 'LOW'
    energy_consumption_kwh: float = 0.0
    active_region: str = settings.DEFAULT_REGION
    cooling_efficiency: float = 1.0

@dataclass
class CoolingSystem:
    mode: str = 'AUTO' # AUTO, MANUAL, ECO, TURBO
    fan_speed: float = 60.0 # 0-100%
    coolant_flow_rate: float = 85.0 # L/min
    target_temp: float = 22.0 # Celsius
    pue: float = 1.12
    power_limit: float = 5000.0 # Watts
    thermal_threshold: float = 80.0 # Celsius
    cost_per_kwh: float = 0.14

@dataclass
class ComputeNode:
    id: str
    name: str
    type: str # CPU_CLUSTER, GPU_WORKER, QUANTUM_QPU, EDGE_GATEWAY
    status: str # ONLINE, MAINTENANCE, PROVISIONING, ERROR
    region: str
    specs: Dict[str, Any]
    metrics: Dict[str, float] = field(default_factory=lambda: {
        'load_cpu': 0.0, 'load_memory': 0.0, 'temperature': 20.0,
        'power_draw_w': 10.0, 'active_threads': 0
    })
    uptime: int = 0
    ip_address: str = "127.0.0.1"

@dataclass
class Task:
    id: str
    name: str
    type: str
    priority: int # 1-10
    status: str # PENDING, RUNNING, COMPLETED, BLOCKED, FAILED
    progress: float = 0.0
    created_at: float = field(default_factory=time.time)
    dependencies: List[str] = field(default_factory=list)

@dataclass
class EngineConfig:
    offline_mode: bool = False
    max_threads: int = settings.MAX_THREADS
    quantum_simulation_depth: int = settings.DEFAULT_QUANTUM_DEPTH
    encryption_level: str = settings.ENCRYPTION_LEVEL
    auto_scaling: bool = True
    self_healing: bool = True
    geo_fencing: bool = True


class ZLaraCoreEngine(BaseEngine):
    """
    The Central Nervous System of the Z Lara Infrastructure.
    Manages state, modality, task orchestration, and infrastructure simulation.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(ZLaraCoreEngine, cls).__new__(cls)
                cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, '_initialized', False):
            return

        super().__init__("ZLaraCoreEngine")
        self.config = EngineConfig()
        self.metrics = SystemMetrics()
        self.cooling_system = CoolingSystem()

        self.current_modality = ModalityType.GENERAL_PURPOSE
        self.modality_config = MODALITY_CONFIGS[ModalityType.GENERAL_PURPOSE]

        self.tasks: Dict[str, Task] = {}
        self.nodes: List[ComputeNode] = []
        self.metric_history: List[Dict[str, Any]] = []

        self._stop_event = threading.Event()
        self._orchestrator_thread: Optional[threading.Thread] = None

        self._initialize_nodes()
        self._initialized = True
        self.log("INFO", "ZLara Core Engine Initialized.")

    def _initialize_nodes(self):
        """Seed initial cluster state."""
        self.nodes = [
            ComputeNode(
                id='node-01', name='Primary Controller', type='CPU_CLUSTER', status='ONLINE', region='US-VA',
                specs={'cores': 64, 'memory_gb': 256, 'architecture': 'x86_64'},
                metrics={'load_cpu': 15, 'load_memory': 30, 'temperature': 42, 'power_draw_w': 350, 'active_threads': 120},
                uptime=145000, ip_address='10.0.1.5'
            ),
            ComputeNode(
                id='node-02', name='Vector Worker A', type='GPU_WORKER', status='ONLINE', region='US-VA',
                specs={'cores': 32, 'memory_gb': 128, 'architecture': 'CUDA'},
                metrics={'load_cpu': 5, 'load_memory': 10, 'temperature': 38, 'power_draw_w': 120, 'active_threads': 45},
                uptime=145000, ip_address='10.0.1.6'
            ),
             ComputeNode(
                id='node-03', name='Quantum Bridge', type='QUANTUM_QPU', status='MAINTENANCE', region='US-VA',
                specs={'cores': 12, 'memory_gb': 64, 'architecture': 'Superconducting'},
                metrics={'load_cpu': 0, 'load_memory': 5, 'temperature': 0.015, 'power_draw_w': 2500, 'active_threads': 2},
                uptime=8000, ip_address='10.0.2.1'
            )
        ]

    def start(self) -> None:
        """Start the orchestration loop in a background thread."""
        if self.is_running:
            return

        self._stop_event.clear()
        self._orchestrator_thread = threading.Thread(target=self._orchestration_loop, daemon=True)
        self._orchestrator_thread.start()
        self.is_running = True
        self.log("INFO", "Orchestration loop started.")

    def stop(self) -> None:
        """Stop the orchestration loop."""
        if not self.is_running:
            return

        self._stop_event.set()
        if self._orchestrator_thread:
            self._orchestrator_thread.join(timeout=5)
        self.is_running = False
        self.log("INFO", "Orchestration loop stopped.")

    def get_status(self) -> dict:
        """Return full system status."""
        return {
            'running': self.is_running,
            'modality': self.current_modality.value,
            'metrics': asdict(self.metrics),
            'active_tasks': len([t for t in self.tasks.values() if t.status == 'RUNNING']),
            'total_nodes': len(self.nodes)
        }

    def set_modality(self, modality_type: ModalityType):
        """Switch the system modality."""
        if modality_type not in MODALITY_CONFIGS:
            self.log("ERROR", f"Invalid modality type: {modality_type}")
            return

        self.current_modality = modality_type
        self.modality_config = MODALITY_CONFIGS[modality_type]
        self.log("INFO", f"Switched to modality: {modality_type.value}")

    # --- Task Management ---

    def create_task(self, name: str, type: str, priority: int = 5, dependencies: List[str] = None) -> str:
        """Create a new task and add it to the queue."""
        if dependencies is None:
            dependencies = []

        # Check GeoFencing
        if self.config.geo_fencing and type == 'ANALYSIS' and self.metrics.active_region == 'EU-DE':
            self.log("WARN", f"Task '{name}' blocked by Geo-Fencing rules in EU-DE.")
            return ""

        # Validate Dependencies
        if dependencies:
            missing = [d for d in dependencies if d not in self.tasks]
            if missing:
                self.log("ERROR", f"Creation Failed: Dependencies not found {missing}")
                return ""

        task_id = str(uuid.uuid4())
        initial_status = 'PENDING'

        # Check if blocked by dependencies
        if dependencies:
            all_met = all(self.tasks[d].status == 'COMPLETED' for d in dependencies)
            if not all_met:
                initial_status = 'BLOCKED'

        task = Task(id=task_id, name=name, type=type, priority=priority, status=initial_status, dependencies=dependencies)
        self.tasks[task_id] = task
        self.log("INFO", f"Job Queued: {name} [Status: {initial_status}]")

        return task_id

    def cancel_task(self, task_id: str):
        if task_id in self.tasks:
            del self.tasks[task_id]
            self.log("WARN", f"Task {task_id[:8]} cancelled by user.")

    def get_tasks(self) -> List[Dict]:
        return [asdict(t) for t in self.tasks.values()]

    # --- Orchestration Logic ---

    def _orchestration_loop(self):
        """Main physics and logic loop running in background."""
        while not self._stop_event.is_set():
            try:
                self._orchestrate()
            except Exception as e:
                self.log("ERROR", f"Orchestration Error: {str(e)}")
            time.sleep(settings.ORCHESTRATION_INTERVAL_SECONDS)

    def _orchestrate(self):
        """Single tick of the orchestration logic."""

        # 1. Simulate Latency
        self._simulate_latency()

        # 2. Cooling & Thermal Physics
        self._simulate_thermals()

        # 3. Task Progress Simulation
        self._process_tasks()

        # 4. Auto-Scaling Check
        self._check_scaling()

        # 5. Metrics History
        self._update_history()

    def _simulate_latency(self):
        base_latency = 20 if self.metrics.active_region == 'US-VA' else 100
        variance = random.uniform(0, 10)
        self.metrics.network_latency = base_latency + variance

    def _simulate_thermals(self):
        """
        Physics-based simulation of node thermals based on load and cooling.
        """
        # Auto-Cooling Logic
        if self.cooling_system.mode == 'AUTO':
            max_temp = max([n.metrics['temperature'] for n in self.nodes], default=20)
            if max_temp > 60 and self.cooling_system.fan_speed < 100:
                self.cooling_system.fan_speed += 5
            elif max_temp < 40 and self.cooling_system.fan_speed > 20:
                self.cooling_system.fan_speed -= 2

        # Calculate PUE
        self.cooling_system.pue = 1.05 + ((self.cooling_system.fan_speed / 100.0) * 0.3)
        self.metrics.cooling_efficiency = 2 - self.cooling_system.pue

        # Update Nodes
        active_tasks_count = len([t for t in self.tasks.values() if t.status == 'RUNNING'])
        online_nodes = [n for n in self.nodes if n.status == 'ONLINE']

        if not online_nodes:
            return

        base_load = (active_tasks_count * 5) / len(online_nodes) if online_nodes else 0

        for node in self.nodes:
            if node.status != 'ONLINE':
                continue

            # Load Physics
            drift = (random.random() - 0.5) * 5
            target_cpu = min(100.0, max(5.0, base_load + drift))
            node.metrics['load_cpu'] += (target_cpu - node.metrics['load_cpu']) * 0.3 # Smooth transition

            # Temperature Physics
            heat_generated = node.metrics['load_cpu'] * 0.8
            cooling_factor = (self.cooling_system.fan_speed / 100.0) * 40
            target_temp = 30 + heat_generated - cooling_factor
            node.metrics['temperature'] += (target_temp - node.metrics['temperature']) * 0.1

            # Power Physics
            eco_factor = 0.8 if self.cooling_system.mode == 'ECO' else 1.0
            base_power = (2000 if node.type == 'QUANTUM_QPU' else 100) * eco_factor
            compute_power = (node.metrics['load_cpu'] * 3.5) * eco_factor
            node.metrics['power_draw_w'] = (base_power + compute_power) * self.cooling_system.pue

            node.uptime += 2

            # Thermal Alerts
            if node.metrics['temperature'] > self.cooling_system.thermal_threshold:
                self.log("ENERGY", f"Node {node.id} OVERHEATING ({node.metrics['temperature']:.1f}C)")

    def _process_tasks(self):
        """Advance progress on running tasks and handle dependencies."""

        # Advance Running Tasks
        for task_id, task in list(self.tasks.items()):
            if task.status == 'RUNNING':
                speed = 2 + (task.priority * 0.5) + (random.random() * 5)
                task.progress += speed
                if task.progress >= 100:
                    task.progress = 100
                    task.status = 'COMPLETED'
                    self.log("TASK_MANAGER", f"Job Complete: {task.name}")
                    self._check_dependencies_for_completion(task_id)
            elif task.status == 'PENDING':
                task.status = 'RUNNING' # Simple FIFO for now

    def _check_dependencies_for_completion(self, completed_task_id: str):
        """Unblock tasks that were waiting on this one."""
        for task in self.tasks.values():
            if task.status == 'BLOCKED' and completed_task_id in task.dependencies:
                # Check if ALL dependencies are now complete
                all_met = all(self.tasks[d].status == 'COMPLETED' for d in task.dependencies)
                if all_met:
                    task.status = 'PENDING'
                    self.log("ORCHESTRATOR", f"Dependencies met for '{task.name}'. Unblocking.")

    def _check_scaling(self):
        """Provision nodes if load is high."""
        total_cpu = sum(n.metrics['load_cpu'] for n in self.nodes)
        avg_cpu = total_cpu / len(self.nodes) if self.nodes else 0
        self.metrics.cpu_usage = avg_cpu

        if avg_cpu > 90 and self.config.auto_scaling:
             # Check if we are already scaling
             if not any(t.type == 'SCALING' and t.status != 'COMPLETED' for t in self.tasks.values()):
                 self.log("ORCHESTRATOR", f"Cluster Load Critical ({avg_cpu:.1f}%). Engaging Auto-Scaler.")
                 self.create_task('Provision Node', 'SCALING', 10)
                 self._provision_node('CPU_CLUSTER', self.metrics.active_region)

    def _provision_node(self, type_str: str, region: str):
        node = ComputeNode(
            id=f"node-{random.randint(1000, 9999)}",
            name=f"Provisioned {type_str}",
            type=type_str,
            status='PROVISIONING',
            region=region,
            specs={}, # Simplified
            uptime=0
        )
        self.nodes.append(node)

        # Simulate provisioning delay via thread or just let the next tick handle status change
        # For simplicity, we'll set it to ONLINE after a random delay in the main loop logic
        # But here we just add it.
        # Let's verify provisioning in the loop for realism if we had more complex logic.
        # For now, immediate online for testability.
        node.status = 'ONLINE'
        self.log("INFRA", f"Node {node.id} provisioned.")

    def _update_history(self):
        self.metric_history.append({
            'timestamp': time.time(),
            'cpu': self.metrics.cpu_usage,
            'memory': self.metrics.memory_usage
        })
        if len(self.metric_history) > 60:
            self.metric_history.pop(0)


# --- Unit Tests ---
if __name__ == "__main__":
    import unittest

    class TestZLaraCoreEngine(unittest.TestCase):
        def setUp(self):
            # Reset Singleton for testing (Warning: Hacky but necessary for unit tests of singletons)
            if ZLaraCoreEngine._instance:
                ZLaraCoreEngine._instance.stop()
                ZLaraCoreEngine._instance = None
            self.engine = ZLaraCoreEngine()

        def tearDown(self):
            self.engine.stop()

        def test_singleton(self):
            engine2 = ZLaraCoreEngine()
            self.assertIs(self.engine, engine2)

        def test_modality_switch(self):
            self.engine.set_modality(ModalityType.MEDICAL)
            self.assertEqual(self.engine.current_modality, ModalityType.MEDICAL)
            self.assertEqual(self.engine.modality_config['description'], "HIPAA-compliant data handling, patient workflows")

        def test_task_creation_execution(self):
            task_id = self.engine.create_task("Test Task", "TEST", 10)
            self.assertIn(task_id, self.engine.tasks)
            self.assertEqual(self.engine.tasks[task_id].status, 'PENDING')

            # Simulate orchestration tick
            self.engine._process_tasks()
            self.assertEqual(self.engine.tasks[task_id].status, 'RUNNING')

            # Simulate completion
            self.engine.tasks[task_id].progress = 99
            self.engine._process_tasks() # Should bump to 100+
            self.assertEqual(self.engine.tasks[task_id].status, 'COMPLETED')

        def test_dependency_resolution(self):
            t1 = self.engine.create_task("Task 1", "TEST")
            t2 = self.engine.create_task("Task 2", "TEST", dependencies=[t1])

            self.assertEqual(self.engine.tasks[t2].status, 'BLOCKED')

            # Complete T1
            self.engine.tasks[t1].status = 'COMPLETED'
            self.engine._check_dependencies_for_completion(t1)

            self.assertEqual(self.engine.tasks[t2].status, 'PENDING')

        def test_auto_scaling(self):
            # Artificially load nodes
            for node in self.engine.nodes:
                node.metrics['load_cpu'] = 95.0

            self.engine._check_scaling()
            # Should have created a scaling task
            scaling_tasks = [t for t in self.engine.tasks.values() if t.type == 'SCALING']
            self.assertTrue(len(scaling_tasks) > 0)

    # Run tests
    unittest.main()
