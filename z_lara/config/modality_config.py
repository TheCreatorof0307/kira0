"""
Modality Configurations for Z Lara System
"""
from enum import Enum
from typing import Dict, Any, List

class ModalityType(Enum):
    GENERAL_PURPOSE = "General Purpose"
    DATA_SCIENCE = "Data Science"
    ENGINEERING = "Engineering"
    PHYSICS = "Physics"
    GENERAL_SCIENCES = "General Sciences"
    BUSINESS_INTELLIGENCE = "Business Intelligence"
    MEDICAL = "Medical"
    EDUCATIONAL = "Educational"

# Base configuration for all modalities
BASE_MODALITY_CONFIG = {
    "theme": "default",
    "layout": "standard",
    "sidebar_modules": ["Files", "Tasks", "Settings"],
    "security_level": "standard",
    "tools": ["Notepad", "Calculator"]
}

MODALITY_CONFIGS: Dict[ModalityType, Dict[str, Any]] = {
    ModalityType.GENERAL_PURPOSE: {
        **BASE_MODALITY_CONFIG,
        "description": "Default modality with standard data management and analysis capabilities",
        "primary_color": "#2196F3",
    },
    ModalityType.DATA_SCIENCE: {
        **BASE_MODALITY_CONFIG,
        "description": "Advanced statistical tools, research workflows, model management",
        "theme": "dark",
        "sidebar_modules": ["Jupyter", "Datasets", "Experiments", "Models", "Visualization"],
        "tools": ["Python Kernel", "Pandas Profiler", "ML Pipeline"],
        "primary_color": "#4CAF50",
    },
    ModalityType.ENGINEERING: {
        **BASE_MODALITY_CONFIG,
        "description": "CAD integration, simulation tools, project management",
        "theme": "industrial",
        "sidebar_modules": ["CAD Viewer", "Simulations", "Blueprints", "Resources"],
        "tools": ["Unit Converter", "Material Database", "Load Calculator"],
        "primary_color": "#FF9800",
    },
    ModalityType.PHYSICS: {
        **BASE_MODALITY_CONFIG,
        "description": "Computational physics tools, experiment data analysis",
        "theme": "scientific",
        "sidebar_modules": ["Simulation Engine", "Particle Tracker", "Data Analysis"],
        "tools": ["Quantum Simulator", "Equation Solver", "Tensor visualizer"],
        "primary_color": "#9C27B0",
    },
    ModalityType.GENERAL_SCIENCES: {
        **BASE_MODALITY_CONFIG,
        "description": "Research tools, experiment design, data collection",
        "sidebar_modules": ["Lab Notebook", "Hypothesis Tracker", "Literature Search"],
        "tools": ["Reference Manager", "Statistics Calculator"],
        "primary_color": "#00BCD4",
    },
    ModalityType.BUSINESS_INTELLIGENCE: {
        **BASE_MODALITY_CONFIG,
        "description": "Financial tracking, inventory management, logistics optimization",
        "layout": "dashboard",
        "sidebar_modules": ["Dashboards", "Reports", "KPIs", "Inventory", "Financials"],
        "tools": ["Forecasting Engine", "Currency Converter", "Ledger"],
        "primary_color": "#607D8B",
    },
    ModalityType.MEDICAL: {
        **BASE_MODALITY_CONFIG,
        "description": "HIPAA-compliant data handling, patient workflows",
        "security_level": "high-hipaa",
        "sidebar_modules": ["Patients", "Imaging", "Records", "Schedule"],
        "tools": ["DICOM Viewer", "Symptom Checker", "Drug Interaction DB"],
        "primary_color": "#F44336",
    },
    ModalityType.EDUCATIONAL: {
        **BASE_MODALITY_CONFIG,
        "description": "Curriculum management, student performance tracking",
        "theme": "accessible",
        "sidebar_modules": ["Classes", "Students", "Curriculum", "Grades"],
        "tools": ["Whiteboard", "Quiz Maker", "Progress Tracker"],
        "primary_color": "#FFC107",
    }
}
