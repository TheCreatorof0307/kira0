"""
Z-Lara CLI Interface.

Provides a command-line interface to interact with the Z-Lara Multi-Layered Hybrid
Adaptive Intelligence System.
"""

import click
import json
import logging
from typing import List
from config.settings import Settings
from core.z_lara_engine import ZLaraAdvancedEngine
from config.logger import setup_logger

# Configure logger for CLI to be less verbose unless requested
logger = setup_logger("cli")

@click.group()
def cli():
    """Z-Lara Enterprise System Interface."""
    Settings.ensure_dirs()
    pass

@cli.command()
@click.option('--data', required=True, help='Data content to ingest')
@click.option('--source', default='cli', help='Source of the data')
def ingest(data, source):
    """Ingest data into the system."""
    engine = ZLaraAdvancedEngine()

    # Try parsing as JSON, else string
    try:
        payload = json.loads(data)
    except json.JSONDecodeError:
        payload = data

    result = engine.process_request({
        "type": "ingest",
        "data": payload,
        "source": source
    })
    click.echo(json.dumps(result, indent=2))

@cli.command()
@click.option('--features', required=True, help='Comma-separated feature list (e.g. 1,0,1)')
@click.option('--modality', default='general', help='Intelligence Modality')
@click.option('--complexity', default=50, help='Task complexity (0-100)')
def predict(features, modality, complexity):
    """Run a prediction task."""
    engine = ZLaraAdvancedEngine()

    try:
        feat_list = [float(x) for x in features.split(',')]
    except ValueError:
        click.echo("Error: Features must be numeric.")
        return

    result = engine.process_request({
        "type": "predict",
        "modality": modality,
        "features": feat_list,
        "complexity": complexity
    })
    click.echo(json.dumps(result, indent=2))

@cli.command()
@click.option('--text', required=True, help='Text to analyze')
def nlp(text):
    """Analyze text sentiment."""
    engine = ZLaraAdvancedEngine()
    result = engine.process_request({
        "type": "nlp",
        "text": text
    })
    click.echo(json.dumps(result, indent=2))

@cli.command()
@click.option('--modality', default='physics', help='Intelligence Modality')
@click.option('--target', default=0.0, help='Optimization target')
def optimize(modality, target):
    """Run quantum-inspired optimization."""
    engine = ZLaraAdvancedEngine()
    result = engine.process_request({
        "type": "optimize",
        "modality": modality,
        "target": target
    })
    click.echo(json.dumps(result, indent=2))

@cli.command()
def scenario():
    """Run a full adaptive scenario simulation."""
    engine = ZLaraAdvancedEngine()
    click.echo("=== Starting Z-Lara Adaptive Scenario ===\n")

    # 1. Ingest Data
    click.echo("[1] Ingesting Training Data...")
    res = engine.process_request({"type": "ingest", "data": {"samples": 100}, "source": "simulation"})
    click.echo(f"    Result: {res}\n")

    # 2. Prediction (Normal)
    click.echo("[2] Performing Prediction (Medical Modality)...")
    res = engine.process_request({
        "type": "predict",
        "modality": "medical",
        "features": [0.5, 0.5],
        "complexity": 80 # Force Cloud
    })
    click.echo(f"    Result: {res}\n")

    # 3. Simulate Feedback Loop
    click.echo("[3] Simulating Feedback Loop (Performance Degradation)...")
    click.echo("    Sending negative feedback signals...")

    adapted = False
    for i in range(15):
        # Accuracy 0.4 triggers adaptation (Threshold 0.85)
        res = engine.process_request({"type": "feedback", "accuracy": 0.4})
        if res.get("status") == "adapted":
            click.echo(f"    >>> ITERATION {i+1}: SYSTEM ADAPTED! <<<")
            click.echo(f"    Message: {res['message']}")
            adapted = True
            break
        else:
            click.echo(f"    Iteration {i+1}: Feedback recorded.")

    if not adapted:
        click.echo("    Warning: Adaptation did not trigger (check thresholds).")

    click.echo("\n=== Scenario Complete ===")

if __name__ == "__main__":
    cli()
