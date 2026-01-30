"""
Quantum Simulation Engine Component
"""
import numpy as np
import cmath
import math
import random
from typing import List, Dict, Tuple, Any, Optional

from z_lara.core.base import BaseEngine, ZLaraException

class QuantumError(ZLaraException):
    """Specific exception for Quantum operations."""
    pass

class QuantumSimulationEngine(BaseEngine):
    """
    Simulates a Quantum Processing Unit (QPU).
    Manages quantum state vectors, applies gates, and performs measurements.
    """

    def __init__(self, num_qubits: int = 2):
        super().__init__("QuantumSimulationEngine")
        self.num_qubits = num_qubits
        self.state_vector = self._initialize_state(num_qubits)
        self.gates_applied = 0
        self.entanglement_map: Dict[int, List[int]] = {}

        # Define Standard Gates
        self.GATE_H = 1/math.sqrt(2) * np.array([[1, 1], [1, -1]], dtype=complex)
        self.GATE_X = np.array([[0, 1], [1, 0]], dtype=complex)
        self.GATE_Z = np.array([[1, 0], [0, -1]], dtype=complex)
        self.GATE_I = np.array([[1, 0], [0, 1]], dtype=complex)

        self.log("INFO", f"Initialized Quantum Simulator with {num_qubits} qubits.")

    def start(self) -> None:
        self.is_running = True
        self.log("INFO", "Quantum Engine Active.")

    def stop(self) -> None:
        self.is_running = False
        self.log("INFO", "Quantum Engine Stopped.")

    def get_status(self) -> dict:
        return {
            "num_qubits": self.num_qubits,
            "gates_applied": self.gates_applied,
            "entanglement_density": len(self.entanglement_map) / self.num_qubits if self.num_qubits > 0 else 0
        }

    def _initialize_state(self, num_qubits: int) -> np.ndarray:
        """Initialize state vector to |0...0>."""
        size = 2 ** num_qubits
        state = np.zeros(size, dtype=complex)
        state[0] = 1.0  # All qubits in state |0>
        return state

    def reset(self, num_qubits: Optional[int] = None):
        if num_qubits:
            self.num_qubits = num_qubits
        self.state_vector = self._initialize_state(self.num_qubits)
        self.gates_applied = 0
        self.entanglement_map = {}
        self.log("INFO", "Quantum Register Reset.")

    def apply_gate(self, gate_matrix: np.ndarray, target_qubit: int):
        """
        Apply a single-qubit gate to the target qubit.
        Uses Kronecker product to build the full system operator.
        """
        if not self.is_running:
            raise QuantumError("Engine is not running.")
        if target_qubit >= self.num_qubits:
            raise QuantumError(f"Target qubit {target_qubit} out of range (0-{self.num_qubits-1})")

        # Construct full operator: I x ... x Gate x ... x I
        # Note: In Kronecker product convention, qubit 0 is usually the most significant bit or least.
        # Here we assume tensor product order q0 (x) q1 (x) ... (x) qN

        op = np.array([[1]], dtype=complex)

        for i in range(self.num_qubits):
            if i == target_qubit:
                op = np.kron(op, gate_matrix)
            else:
                op = np.kron(op, self.GATE_I)

        self.state_vector = np.dot(op, self.state_vector)
        self.gates_applied += 1
        # Normalize to prevent drift
        norm = np.linalg.norm(self.state_vector)
        if norm > 0:
            self.state_vector = self.state_vector / norm

    def apply_hadamard(self, target_qubit: int):
        """Puts qubit into superposition."""
        self.apply_gate(self.GATE_H, target_qubit)

    def apply_pauli_x(self, target_qubit: int):
        """Bit flip (NOT gate)."""
        self.apply_gate(self.GATE_X, target_qubit)

    def apply_cnot(self, control: int, target: int):
        """
        Controlled-NOT gate. Entangles qubits.
        Implementation for arbitrary control/target indices is complex with just Kronecker.
        We will implement a simplified 2-qubit logic or a swap-based approach for general cases.
        For rigorous simulation, we construct the permutation matrix.
        """
        if control == target:
            raise QuantumError("Control and Target cannot be the same qubit.")

        # Register entanglement
        if control not in self.entanglement_map: self.entanglement_map[control] = []
        if target not in self.entanglement_map[control]: self.entanglement_map[control].append(target)

        # Construct Operator
        # P0 = |0><0| (x) I...
        # P1 = |1><1| (x) X...

        # Projectors for control qubit
        P0 = np.array([[1, 0], [0, 0]], dtype=complex)
        P1 = np.array([[0, 0], [0, 1]], dtype=complex)

        op0 = np.array([[1]], dtype=complex)
        op1 = np.array([[1]], dtype=complex)

        for i in range(self.num_qubits):
            if i == control:
                op0 = np.kron(op0, P0)
                op1 = np.kron(op1, P1)
            elif i == target:
                op0 = np.kron(op0, self.GATE_I) # If control is 0, do nothing to target
                op1 = np.kron(op1, self.GATE_X) # If control is 1, apply X to target
            else:
                op0 = np.kron(op0, self.GATE_I)
                op1 = np.kron(op1, self.GATE_I)

        full_op = op0 + op1
        self.state_vector = np.dot(full_op, self.state_vector)
        self.gates_applied += 1

    def measure(self) -> str:
        """
        Collapses the state vector based on probabilities.
        Returns binary string of the state.
        """
        probabilities = np.abs(self.state_vector) ** 2
        # Floating point errors might make sum != 1.0 exactly
        probabilities /= np.sum(probabilities)

        states = list(range(len(probabilities)))
        outcome_idx = np.random.choice(states, p=probabilities)

        # Collapse state
        self.state_vector = np.zeros(len(probabilities), dtype=complex)
        self.state_vector[outcome_idx] = 1.0

        # Format as binary string
        binary_string = format(outcome_idx, f'0{self.num_qubits}b')
        return binary_string

    def run_algorithm(self, algo_name: str) -> str:
        """Run predefined algorithms."""
        self.reset()
        self.start()

        if algo_name == "BELL_STATE":
            # Creates Bell Pair: 1/sqrt(2) * (|00> + |11>)
            if self.num_qubits < 2:
                raise QuantumError("Bell State requires at least 2 qubits.")

            self.apply_hadamard(0)
            self.apply_cnot(0, 1)
            result = self.measure()
            return result

        elif algo_name == "SUPERPOSITION":
            for i in range(self.num_qubits):
                self.apply_hadamard(i)
            return self.measure()

        else:
            raise QuantumError(f"Unknown algorithm: {algo_name}")

if __name__ == "__main__":
    import unittest

    class TestQuantumEngine(unittest.TestCase):
        def setUp(self):
            self.engine = QuantumSimulationEngine(num_qubits=2)
            self.engine.start()

        def test_initialization(self):
            # State should be [1, 0, 0, 0]
            self.assertEqual(self.engine.state_vector[0], 1.0+0j)
            self.assertEqual(np.sum(np.abs(self.engine.state_vector)**2), 1.0)

        def test_hadamard(self):
            self.engine.apply_hadamard(0)
            # State should be 1/sqrt(2) (|00> + |10>) -> [1/sqrt(2), 0, 1/sqrt(2), 0]
            # Assuming q0 is first in kron product order
            # Actually, standard convention varies. My implementation: q0 (x) q1.
            # q0 is MSB or LSB?
            # If q0 is first term in Kron, it's the "outer" dimension (MSB usually).
            # Let's verify via probability.
            probs = np.abs(self.engine.state_vector)**2
            self.assertAlmostEqual(probs[0], 0.5) # 00
            self.assertAlmostEqual(probs[2], 0.5) # 10 (binary 2)
            self.assertAlmostEqual(probs[1], 0.0)
            self.assertAlmostEqual(probs[3], 0.0)

        def test_bell_state(self):
            # Run Bell State logic manually
            self.engine.apply_hadamard(0)
            self.engine.apply_cnot(0, 1)

            # Should be |00> + |11> ( indices 0 and 3 )
            probs = np.abs(self.engine.state_vector)**2
            self.assertAlmostEqual(probs[0], 0.5)
            self.assertAlmostEqual(probs[3], 0.5)
            self.assertAlmostEqual(probs[1], 0.0)
            self.assertAlmostEqual(probs[2], 0.0)

            # Measurement should be either '00' or '11'
            res = self.engine.measure()
            self.assertTrue(res in ['00', '11'])

    unittest.main()
