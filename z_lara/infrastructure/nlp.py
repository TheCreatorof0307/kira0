"""
Natural Language Processor Component
"""
import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from z_lara.core.base import BaseEngine

@dataclass
class Intent:
    name: str
    confidence: float
    entities: Dict[str, str]

class NaturalLanguageProcessor(BaseEngine):
    """
    Rule-based NLP engine for parsing system commands and queries.
    """

    def __init__(self):
        super().__init__("NaturalLanguageProcessor")
        self.intents = {
            r"(?i)create task (?P<task_name>.+)": "CREATE_TASK",
            r"(?i)analyze (?P<dataset>.+)": "ANALYZE_DATA",
            r"(?i)switch to (?P<modality>.+) mode": "SWITCH_MODALITY",
            r"(?i)status report": "GET_STATUS",
            r"(?i)deploy node (?P<type>.+) in (?P<region>.+)": "DEPLOY_NODE"
        }

    def start(self) -> None:
        self.is_running = True
        self.log("INFO", "NLP Engine Ready.")

    def stop(self) -> None:
        self.is_running = False
        self.log("INFO", "NLP Engine Stopped.")

    def get_status(self) -> dict:
        return {"patterns_loaded": len(self.intents)}

    def parse(self, text: str) -> Intent:
        """
        Parse text and return best matching intent.
        """
        best_match = None
        best_intent = "UNKNOWN"
        entities = {}

        for pattern, intent_name in self.intents.items():
            match = re.match(pattern, text)
            if match:
                best_match = match
                best_intent = intent_name
                entities = match.groupdict()
                break # First match priority

        confidence = 1.0 if best_match else 0.0

        # Simple keyword fallback
        if not best_match:
            if "error" in text.lower():
                best_intent = "REPORT_ERROR"
                confidence = 0.5
            elif "help" in text.lower():
                best_intent = "HELP"
                confidence = 0.8

        return Intent(name=best_intent, confidence=confidence, entities=entities)

if __name__ == "__main__":
    import unittest

    class TestNLP(unittest.TestCase):
        def setUp(self):
            self.nlp = NaturalLanguageProcessor()

        def test_parse_create_task(self):
            res = self.nlp.parse("Create task Fix Bugs")
            self.assertEqual(res.name, "CREATE_TASK")
            self.assertEqual(res.entities['task_name'], "Fix Bugs")

        def test_parse_modality(self):
            res = self.nlp.parse("Switch to Medical mode")
            self.assertEqual(res.name, "SWITCH_MODALITY")
            self.assertEqual(res.entities['modality'], "Medical")

        def test_unknown(self):
            res = self.nlp.parse("Blah blah")
            self.assertEqual(res.name, "UNKNOWN")
            self.assertEqual(res.confidence, 0.0)

    unittest.main()
