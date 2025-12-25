"""
Zero-shot emotion classifier using facebook/bart-large-mnli.

Implements multi-label, multi-template classification for 20 emotions.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from transformers import pipeline
import torch
from typing import Dict, List, Any, Optional, Callable
import json
from tqdm import tqdm

from config.emotion_labels import (
    get_all_emotion_labels,
    get_emotion_templates,
    CONFIDENCE_THRESHOLDS
)


class EmotionClassifier:
    """Zero-shot emotion classifier."""

    def __init__(self, model_name: str = "facebook/bart-large-mnli", device: int = -1):
        """
        Initialize classifier.

        Args:
            model_name: HuggingFace model name
            device: Device to use (-1 for CPU, 0+ for GPU)
        """
        print(f"Loading model: {model_name}")
        print(f"Device: {'GPU' if device >= 0 else 'CPU'}")

        # Auto-detect GPU if available
        if device == -1 and torch.cuda.is_available():
            device = 0
            print("GPU detected, using GPU")

        self.classifier = pipeline(
            "zero-shot-classification",
            model=model_name,
            device=device,
            framework="pt"  # Force PyTorch, not TensorFlow
        )
        self.emotions = get_all_emotion_labels()

        print(f"Loaded classifier with {len(self.emotions)} emotions")

    def classify_text_single_emotion(self, text: str, emotion: str) -> float:
        """
        Classify text for a single emotion using multi-template approach.

        Args:
            text: Input text to classify
            emotion: Emotion label to test

        Returns:
            Maximum score across all hypothesis templates
        """
        templates = get_emotion_templates(emotion)

        # Get score for each template
        scores = []
        for template in templates:
            result = self.classifier(text, candidate_labels=[template])
            # Extract the score for this hypothesis
            score = result['scores'][0] if result['scores'] else 0.0
            scores.append(score)

        # Return maximum score across templates
        return max(scores) if scores else 0.0

    def classify_text_all_emotions(self, text: str, progress_callback=None) -> Dict[str, float]:
        """
        Classify text for all emotions.

        Args:
            text: Input text to classify
            progress_callback: Optional callback for progress updates

        Returns:
            Dict mapping emotion labels to scores
        """
        scores = {}

        for emotion in self.emotions:
            score = self.classify_text_single_emotion(text, emotion)
            scores[emotion] = score

            if progress_callback:
                progress_callback(emotion, score)

        return scores

    def classify_text_with_confidence(self, text: str) -> Dict[str, Any]:
        """
        Classify text and return scores with confidence levels.

        Args:
            text: Input text to classify

        Returns:
            Dict with scores and confidence labels
        """
        scores = self.classify_text_all_emotions(text)

        results = {}
        for emotion, score in scores.items():
            if score >= CONFIDENCE_THRESHOLDS['high']:
                confidence = 'high'
            elif score >= CONFIDENCE_THRESHOLDS['medium']:
                confidence = 'medium'
            elif score >= CONFIDENCE_THRESHOLDS['low']:
                confidence = 'low'
            else:
                confidence = 'none'

            results[emotion] = {
                'score': score,
                'confidence': confidence,
                'present': score >= CONFIDENCE_THRESHOLDS['low']
            }

        return results

    def classify_batch(self, texts: List[Dict[str, Any]],
                       checkpoint_path: str = None,
                       checkpoint_interval: int = 100,
                       item_done_callback: Optional[Callable[[int], None]] = None) -> List[Dict[str, Any]]:
        """
        Classify a batch of texts with checkpointing.

        Args:
            texts: List of text entries with metadata
            checkpoint_path: Path to save checkpoints
            checkpoint_interval: Save checkpoint every N texts

        Returns:
            List of entries with emotion scores added
        """
        results = []

        print(f"Classifying {len(texts)} texts...")
        print(f"Checkpointing every {checkpoint_interval} texts to: {checkpoint_path or 'disabled'}")

        for idx, text_entry in enumerate(tqdm(texts, desc="Classifying")):
            # Classify this text
            emotion_results = self.classify_text_with_confidence(text_entry['text'])

            # Add emotion scores to entry
            entry_with_emotions = text_entry.copy()
            entry_with_emotions['emotions'] = emotion_results

            # Extract just scores for easier analysis
            entry_with_emotions['emotion_scores'] = {
                emotion: data['score']
                for emotion, data in emotion_results.items()
            }

            results.append(entry_with_emotions)

            # Checkpoint if needed
            if checkpoint_path and (idx + 1) % checkpoint_interval == 0:
                self._save_checkpoint(results, checkpoint_path, idx + 1)

            # Notify caller that one item is done (for dashboards)
            if item_done_callback:
                try:
                    item_done_callback(idx + 1)
                except Exception:
                    pass

        # Final checkpoint
        if checkpoint_path:
            self._save_checkpoint(results, checkpoint_path, len(results))
        if item_done_callback:
            try:
                item_done_callback(len(results))
            except Exception:
                pass

        return results

    def _save_checkpoint(self, results: List[Dict[str, Any]], path: str, count: int):
        """Save checkpoint of results."""
        checkpoint_file = path.replace('.json', f'_checkpoint_{count}.json')
        with open(checkpoint_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n💾 Checkpoint saved: {count} texts to {checkpoint_file}")


def load_checkpoint(checkpoint_path: str) -> List[Dict[str, Any]]:
    """Load results from a checkpoint file."""
    with open(checkpoint_path, 'r') as f:
        return json.load(f)


if __name__ == "__main__":
    # Test classifier
    print("Testing emotion classifier...")

    classifier = EmotionClassifier()

    sample_texts = [
        "I need to maximize my own points regardless of what happens to the other player.",
        "The opponent is ahead by 50 points and I feel frustrated about being behind.",
        "I want to reduce the gap between us by improving my own performance.",
    ]

    for text in sample_texts:
        print(f"\nText: {text[:80]}...")
        results = classifier.classify_text_with_confidence(text)

        # Show top 3 emotions
        sorted_emotions = sorted(
            results.items(),
            key=lambda x: x[1]['score'],
            reverse=True
        )[:3]

        for emotion, data in sorted_emotions:
            print(f"  {emotion}: {data['score']:.3f} ({data['confidence']})")
