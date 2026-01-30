"""
Enhanced AI/ML Pipeline Component
"""
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from typing import Dict, Any, List, Optional
import pickle

from z_lara.core.base import BaseEngine, ZLaraException

class MLError(ZLaraException):
    pass

class EnhancedMLPipeline(BaseEngine):
    """
    Automated Machine Learning Pipeline manager.
    Handles data preprocessing, feature engineering, and model selection.
    """

    def __init__(self):
        super().__init__("EnhancedMLPipeline")
        self.models: Dict[str, Any] = {}
        self.active_pipeline: Optional[Pipeline] = None

    def start(self) -> None:
        self.is_running = True
        self.log("INFO", "ML Pipeline Ready.")

    def stop(self) -> None:
        self.is_running = False

    def get_status(self) -> dict:
        return {"models_loaded": len(self.models)}

    def create_pipeline(self, config: Dict[str, Any]):
        """
        Builds a scikit-learn pipeline based on config.
        """
        steps = []

        # Preprocessing
        if config.get("standardize"):
            steps.append(('scaler', StandardScaler()))

        # Feature Engineering
        if config.get("pca_components"):
            steps.append(('pca', PCA(n_components=config['pca_components'])))

        # Model
        if config.get("model_type") == "RandomForest":
            steps.append(('rf', RandomForestClassifier(n_estimators=10)))
        else:
            # Default
            steps.append(('rf', RandomForestClassifier()))

        self.active_pipeline = Pipeline(steps)
        self.log("INFO", f"Pipeline created: {[s[0] for s in steps]}")

    def train(self, X: np.ndarray, y: np.ndarray, model_name: str) -> float:
        """
        Train the pipeline and return cross-validation score.
        """
        if not self.active_pipeline:
            raise MLError("No pipeline created.")

        # Cross Validation
        scores = cross_val_score(self.active_pipeline, X, y, cv=3)
        mean_score = np.mean(scores)

        # Fit final model
        self.active_pipeline.fit(X, y)

        # SECURITY WARNING: pickle is used here for simulation purposes.
        # In a production environment dealing with untrusted data,
        # secure serialization (like ONNX) should be used instead of pickle
        # to prevent arbitrary code execution vulnerabilities.
        self.models[model_name] = pickle.dumps(self.active_pipeline)

        self.log("INFO", f"Model '{model_name}' trained. CV Score: {mean_score:.4f}")
        return mean_score

    def predict(self, model_name: str, X: np.ndarray) -> np.ndarray:
        if model_name not in self.models:
            raise MLError(f"Model {model_name} not found.")

        pipeline = pickle.loads(self.models[model_name])
        return pipeline.predict(X)

    def auto_tune(self, X: np.ndarray, y: np.ndarray) -> str:
        """
        Simple simulation of AutoML / Hyperparameter tuning.
        """
        best_score = 0
        best_n = 10

        for n in [10, 50, 100]:
            pipe = Pipeline([('scaler', StandardScaler()), ('rf', RandomForestClassifier(n_estimators=n))])
            score = np.mean(cross_val_score(pipe, X, y, cv=3))
            if score > best_score:
                best_score = score
                best_n = n

        self.log("INFO", f"AutoML finished. Best n_estimators: {best_n} (Score: {best_score:.4f})")
        return f"RandomForest_n{best_n}"

if __name__ == "__main__":
    import unittest

    class TestML(unittest.TestCase):
        def setUp(self):
            self.ml = EnhancedMLPipeline()
            # Generate dummy data
            self.X = np.random.rand(100, 5)
            self.y = np.random.randint(0, 2, 100)

        def test_pipeline_train(self):
            self.ml.create_pipeline({"standardize": True, "model_type": "RandomForest"})
            score = self.ml.train(self.X, self.y, "test_model")
            self.assertTrue(0 <= score <= 1)
            self.assertIn("test_model", self.ml.models)

        def test_prediction(self):
            self.ml.create_pipeline({})
            self.ml.train(self.X, self.y, "m1")
            preds = self.ml.predict("m1", self.X[:5])
            self.assertEqual(len(preds), 5)

    unittest.main()
