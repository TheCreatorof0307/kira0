"""
Natural Language Processing Infrastructure Component.

Provides modular NLP capabilities including tokenization, sentiment analysis,
and keyword extraction to process unstructured text data.
"""

import re
import logging
from typing import List, Dict, Any, Tuple
from collections import Counter
from config.logger import setup_logger

logger = setup_logger(__name__)

class NLPEngine:
    """
    Core NLP module for text analysis.
    """

    def __init__(self):
        """Initialize NLP resources."""
        # Simple sentiment lexicons for simulation
        self.positive_words = {"good", "great", "excellent", "happy", "positive", "success", "growth"}
        self.negative_words = {"bad", "poor", "failure", "sad", "negative", "loss", "decline"}

    def tokenize(self, text: str) -> List[str]:
        """
        Split text into tokens, lowercased and stripped of punctuation.

        Args:
            text (str): Input text.

        Returns:
            List[str]: List of tokens.
        """
        # Basic regex tokenization
        tokens = re.findall(r'\b\w+\b', text.lower())
        return tokens

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Perform basic sentiment analysis.

        Args:
            text (str): Input text.

        Returns:
            Dict[str, Any]: Score (-1 to 1) and label.
        """
        tokens = self.tokenize(text)
        score = 0

        for token in tokens:
            if token in self.positive_words:
                score += 1
            elif token in self.negative_words:
                score -= 1

        # Normalize score roughly between -1 and 1 based on length
        normalized_score = score / max(len(tokens), 1)

        if normalized_score > 0.1:
            label = "positive"
        elif normalized_score < -0.1:
            label = "negative"
        else:
            label = "neutral"

        return {
            "score": normalized_score,
            "label": label,
            "raw_score": score
        }

    def extract_keywords(self, text: str, top_n: int = 5) -> List[Tuple[str, int]]:
        """
        Extract most frequent words as keywords.

        Args:
            text (str): Input text.
            top_n (int): Number of keywords to return.

        Returns:
            List[Tuple[str, int]]: List of (word, count) tuples.
        """
        tokens = self.tokenize(text)
        # Filter stop words (simple list)
        stop_words = {"the", "a", "an", "in", "on", "at", "to", "for", "of", "and", "is", "are"}
        filtered = [t for t in tokens if t not in stop_words and len(t) > 2]

        counter = Counter(filtered)
        return counter.most_common(top_n)

if __name__ == "__main__":
    # Unit Tests
    print("Running NLP Engine Tests...")

    nlp = NLPEngine()
    test_text = "The project was a great success. Growth is excellent and we are happy."

    # Test Tokenization
    tokens = nlp.tokenize(test_text)
    assert "success" in tokens

    # Test Sentiment
    sentiment = nlp.analyze_sentiment(test_text)
    assert sentiment["label"] == "positive"
    print(f"Sentiment: {sentiment}")

    # Test Keywords
    keywords = nlp.extract_keywords(test_text)
    print(f"Keywords: {keywords}")
    assert len(keywords) > 0

    print("NLPEngine: PASS")
