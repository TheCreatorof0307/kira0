"""
Intelligence Modalities Component.

Defines the 8 core modalities of the Z-Lara system, each tailoring the system's
behavior (confidence thresholds, active modules, processing logic) to a specific domain.
"""

import logging
from typing import Dict, Any, List, Type
from config.logger import setup_logger

logger = setup_logger(__name__)

class ModalityBase:
    """Base class for all intelligence modalities."""

    name: str = "Base"
    confidence_threshold: float = 0.5
    active_modules: List[str] = ["ml", "nlp"]
    description: str = "Base modality."

    def get_config(self) -> Dict[str, Any]:
        """Return the configuration for this modality."""
        return {
            "name": self.name,
            "threshold": self.confidence_threshold,
            "modules": self.active_modules,
            "description": self.description
        }

    def process_context(self, context: str) -> str:
        """
        Adjust context based on modality.

        Args:
            context (str): Input context/query.

        Returns:
            str: Enhanced context.
        """
        return f"[{self.name.upper()} MODE] {context}"

# --- Implementations ---

class GeneralPurpose(ModalityBase):
    name = "General Purpose"
    confidence_threshold = 0.6
    active_modules = ["ml", "nlp", "edge"]
    description = "Balanced performance for everyday tasks."

class DataScience(ModalityBase):
    name = "Data Science"
    confidence_threshold = 0.7
    active_modules = ["ml", "nlp", "visualization", "distributed"]
    description = "Optimized for data analysis and pattern recognition."

class Engineering(ModalityBase):
    name = "Engineering"
    confidence_threshold = 0.8
    active_modules = ["ml", "quantum", "edge"]
    description = "High precision, utilizes simulation and optimization."

class Physics(ModalityBase):
    name = "Physics"
    confidence_threshold = 0.9
    active_modules = ["quantum", "distributed", "ml"]
    description = "Focus on simulation accuracy and complex calculations."

class GeneralSciences(ModalityBase):
    name = "General Sciences"
    confidence_threshold = 0.75
    active_modules = ["nlp", "distributed"]
    description = "Broad scientific knowledge base access."

class BusinessIntelligence(ModalityBase):
    name = "Business Intelligence"
    confidence_threshold = 0.65
    active_modules = ["ml", "visualization", "nlp"]
    description = "Focus on trends, forecasting, and reporting."

class Medical(ModalityBase):
    name = "Medical"
    confidence_threshold = 0.95
    active_modules = ["nlp", "ml", "blockchain"] # Blockchain for audit is critical
    description = "Highest safety and accuracy standards. Audit trails mandatory."

class Educational(ModalityBase):
    name = "Educational"
    confidence_threshold = 0.5
    active_modules = ["nlp", "visualization"]
    description = "Optimized for explanation and engagement."

# --- Factory ---

class ModalityFactory:
    """Factory to retrieve modality instances."""

    _registry: Dict[str, Type[ModalityBase]] = {
        "general": GeneralPurpose,
        "data_science": DataScience,
        "engineering": Engineering,
        "physics": Physics,
        "science": GeneralSciences,
        "business": BusinessIntelligence,
        "medical": Medical,
        "education": Educational
    }

    @classmethod
    def get_modality(cls, name: str) -> ModalityBase:
        """
        Get a modality instance by name.

        Args:
            name (str): Key name of the modality.

        Returns:
            ModalityBase: Instance of the requested modality.
        """
        modality_cls = cls._registry.get(name.lower(), GeneralPurpose)
        logger.info(f"Switched to modality: {modality_cls.name}")
        return modality_cls()

    @classmethod
    def list_modalities(cls) -> List[str]:
        return list(cls._registry.keys())

if __name__ == "__main__":
    # Unit Tests
    print("Running Modalities Tests...")

    # Test Factory
    mode = ModalityFactory.get_modality("medical")
    assert isinstance(mode, Medical)
    assert mode.confidence_threshold == 0.95
    assert "blockchain" in mode.active_modules

    # Test Context Processing
    enhanced = mode.process_context("Patient diagnosis")
    print(f"Enhanced: {enhanced}")
    assert "[MEDICAL MODE]" in enhanced

    # Test Default
    default_mode = ModalityFactory.get_modality("unknown_mode")
    assert isinstance(default_mode, GeneralPurpose)

    print("Modalities: PASS")
