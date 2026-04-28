"""
Quantum Simulation Component.

Provides functional simulation of quantum-inspired optimization algorithms,
specifically Simulated Annealing, to solve complex optimization tasks.
"""

import math
import random
import logging
from typing import Callable, Tuple
from config.logger import setup_logger

logger = setup_logger(__name__)

class QuantumSimulator:
    """
    Simulates quantum-inspired optimization processes.
    """

    def __init__(self, steps: int = 1000, temp: float = 100.0, cooling_rate: float = 0.95):
        """
        Initialize the simulator parameters.

        Args:
            steps (int): Number of iterations.
            temp (float): Initial temperature.
            cooling_rate (float): Rate at which temperature decreases.
        """
        self.steps = steps
        self.temp = temp
        self.cooling_rate = cooling_rate

    def optimize(self, objective_function: Callable[[float], float],
                 bounds: Tuple[float, float]) -> float:
        """
        Perform optimization (finding minimum) using Simulated Annealing.

        Args:
            objective_function (Callable): Function to minimize.
            bounds (Tuple[float, float]): Search space (min, max).

        Returns:
            float: The input value that minimizes the function.
        """
        logger.info("Starting Quantum-Inspired Optimization (Simulated Annealing)...")

        # Random initial state
        current_state = random.uniform(bounds[0], bounds[1])
        current_energy = objective_function(current_state)

        best_state = current_state
        best_energy = current_energy

        temp = self.temp

        for i in range(self.steps):
            # Propose neighbor
            neighbor = current_state + random.uniform(-1, 1) * temp
            neighbor = max(min(neighbor, bounds[1]), bounds[0]) # Clamp to bounds

            neighbor_energy = objective_function(neighbor)

            # Acceptance probability
            if neighbor_energy < current_energy:
                prob = 1.0
            else:
                prob = math.exp((current_energy - neighbor_energy) / temp)

            if random.random() < prob:
                current_state = neighbor
                current_energy = neighbor_energy

                if current_energy < best_energy:
                    best_state = current_state
                    best_energy = current_energy

            # Cool down
            temp *= self.cooling_rate

            if temp < 0.0001:
                break

        logger.info(f"Optimization complete. Best State: {best_state:.4f}, Energy: {best_energy:.4f}")
        return best_state

if __name__ == "__main__":
    # Unit Tests
    print("Running Quantum Simulator Tests...")

    simulator = QuantumSimulator(steps=5000)

    # Test Function: f(x) = (x - 3)^2  (Minimum at x=3)
    def test_func(x):
        return (x - 3)**2

    result = simulator.optimize(test_func, bounds=(-10, 10))
    print(f"Result: {result}")

    assert 2.8 < result < 3.2, "Optimization failed to find minimum near 3"
    print("QuantumSimulator: PASS")
