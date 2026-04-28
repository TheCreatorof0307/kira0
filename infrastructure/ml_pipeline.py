"""
Machine Learning Infrastructure Component.

Provides capabilities for training, inference, and secure model serialization.
Due to environment restrictions preventing ONNX installation, this module implements
a custom JSON-based secure serializer for Scikit-Learn models, strictly avoiding pickle.

Also includes a Reinforcement Learning agent (Q-Learning) for adaptive decision making.
"""

import json
import logging
import random
import numpy as np
from typing import Any, Dict, List, Tuple, Union
from sklearn.linear_model import SGDClassifier, SGDRegressor
from sklearn.preprocessing import StandardScaler
from config.settings import Settings
from config.logger import setup_logger
from pathlib import Path

logger = setup_logger(__name__)

class SecureModelSerializer:
    """
    Handles secure serialization of ML models to JSON, avoiding pickle.
    Mimics ONNX's goal of interoperable, safe model storage.
    """

    @staticmethod
    def save_pipeline(pipeline: 'MLPipeline', name: str):
        """
        Save sklearn linear model coefficients and scaler to JSON.

        Args:
            pipeline: The MLPipeline instance.
            name (str): Model name.
        """
        filepath = Settings.MODELS_DIR / f"{name}.json"

        model = pipeline.model
        scaler = pipeline.scaler

        if not hasattr(model, "coef_"):
            raise ValueError("Only linear models with coef_ are supported for secure JSON serialization.")

        data = {
            "model_type": model.__class__.__name__,
            "model_params": model.get_params(),
            "coef": model.coef_.tolist(),
            "intercept": model.intercept_.tolist(),
            "classes": model.classes_.tolist() if hasattr(model, "classes_") else None,

            # Scaler params
            "scaler_mean": scaler.mean_.tolist() if hasattr(scaler, "mean_") else None,
            "scaler_scale": scaler.scale_.tolist() if hasattr(scaler, "scale_") else None,
            "scaler_var": scaler.var_.tolist() if hasattr(scaler, "var_") else None,
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"Pipeline securely saved to {filepath}")

    @staticmethod
    def load_pipeline(name: str) -> 'MLPipeline':
        """
        Reconstruct pipeline from JSON.

        Args:
            name (str): Model name.

        Returns:
            MLPipeline: The reconstructed pipeline.
        """
        filepath = Settings.MODELS_DIR / f"{name}.json"
        if not filepath.exists():
            raise FileNotFoundError(f"Model {name} not found.")

        with open(filepath, 'r') as f:
            data = json.load(f)

        pipeline = MLPipeline()

        # Reconstruct Model
        if data["model_type"] == "SGDClassifier":
            pipeline.model = SGDClassifier(**data["model_params"])
        elif data["model_type"] == "SGDRegressor":
            pipeline.model = SGDRegressor(**data["model_params"])

        pipeline.model.coef_ = np.array(data["coef"])
        pipeline.model.intercept_ = np.array(data["intercept"])
        if data["classes"]:
            pipeline.model.classes_ = np.array(data["classes"])

        # Reconstruct Scaler
        if data["scaler_mean"]:
            pipeline.scaler.mean_ = np.array(data["scaler_mean"])
            pipeline.scaler.scale_ = np.array(data["scaler_scale"])
            pipeline.scaler.var_ = np.array(data["scaler_var"])
            # We need to trick sklearn into thinking it's fitted
            # Usually setting these attributes is enough, but n_features_in_ might be needed
            # For this demo, we assume inputs match dimension

        pipeline.is_fitted = True
        return pipeline

class MLPipeline:
    """
    Manages the lifecycle of predictive models.
    """

    def __init__(self):
        """Initialize the pipeline."""
        self.model = SGDClassifier(loss="log_loss", penalty="l2") # Logistic Regression
        self.scaler = StandardScaler()
        self.is_fitted = False

    def train(self, X: np.ndarray, y: np.ndarray):
        """
        Train the model.

        Args:
            X (np.ndarray): Features.
            y (np.ndarray): Labels.
        """
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_fitted = True
        logger.info("Model training complete.")

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions.

        Args:
            X (np.ndarray): Features.

        Returns:
            np.ndarray: Predictions.
        """
        if not self.is_fitted:
            raise RuntimeError("Model is not fitted.")

        # If loaded from JSON, scaler might need n_features_in_ set to suppress warnings
        # or we just rely on transform working with mean/scale
        try:
             X_scaled = self.scaler.transform(X)
        except Exception:
             # Fallback if scaler not perfectly reconstructed
             # (Manually apply scaling)
             if hasattr(self.scaler, 'mean_'):
                 X_scaled = (X - self.scaler.mean_) / self.scaler.scale_
             else:
                 X_scaled = X

        return self.model.predict(X_scaled)

    def save(self, name: str):
        """Save pipeline."""
        SecureModelSerializer.save_pipeline(self, name)

    @staticmethod
    def load(name: str) -> 'MLPipeline':
        """Load pipeline."""
        return SecureModelSerializer.load_pipeline(name)


class RLAgent:
    """
    Reinforcement Learning Agent using Q-Learning.
    Adapts behavior based on feedback.
    """

    def __init__(self, actions: List[str], learning_rate: float = 0.1, discount: float = 0.9, epsilon: float = 0.1):
        """
        Initialize Q-Table.

        Args:
            actions (List[str]): Available actions.
        """
        self.actions = actions
        self.lr = learning_rate
        self.gamma = discount
        self.epsilon = epsilon
        self.q_table: Dict[str, Dict[str, float]] = {}

    def get_action(self, state: str) -> str:
        """
        Choose action based on epsilon-greedy policy.
        """
        if state not in self.q_table:
            self.q_table[state] = {a: 0.0 for a in self.actions}

        if random.random() < self.epsilon:
            return random.choice(self.actions)

        # Argmax
        return max(self.q_table[state], key=self.q_table[state].get)

    def update(self, state: str, action: str, reward: float, next_state: str):
        """
        Update Q-Value.
        """
        if state not in self.q_table:
            self.q_table[state] = {a: 0.0 for a in self.actions}
        if next_state not in self.q_table:
            self.q_table[next_state] = {a: 0.0 for a in self.actions}

        old_value = self.q_table[state][action]
        next_max = max(self.q_table[next_state].values())

        new_value = old_value + self.lr * (reward + self.gamma * next_max - old_value)
        self.q_table[state][action] = new_value
        logger.debug(f"Updated Q-Table: {state}->{action} = {new_value:.4f}")

if __name__ == "__main__":
    # Unit Tests
    print("Running ML Pipeline Tests...")
    Settings.ensure_dirs()

    # 1. Test Predictive Model
    pipeline = MLPipeline()
    X = np.array([[0, 0], [1, 1], [1, 0], [0, 1]])
    y = np.array([0, 1, 0, 0]) # AND gate

    pipeline.train(X, y)

    # 2. Test Secure Serialization
    pipeline.save("test_model")

    loaded_pipeline = MLPipeline.load("test_model")
    pred_loaded = loaded_pipeline.predict(np.array([[1, 1]]))

    print(f"Prediction for [1, 1]: {pred_loaded[0]}")
    assert pred_loaded[0] == 1, f"Expected 1, got {pred_loaded[0]}"

    print("ML Serialization: PASS")

    # 3. Test RL Agent
    agent = RLAgent(actions=["left", "right"])
    action = agent.get_action("state1")
    agent.update("state1", action, 10, "state2")
    assert agent.q_table["state1"][action] > 0
    print("RL Agent: PASS")
