#!/usr/bin/env python3
"""
Quick test script to verify the pipeline works on sample texts.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from data.loader import load_all_reasoning_texts
from data.preprocessor import preprocess_all_texts
from core.classifier import EmotionClassifier


def main():
    """Test on a small sample."""
    print("=" * 70)
    print("TESTING NLP PIPELINE ON SAMPLE TEXTS")
    print("=" * 70)

    # Load just a few texts for testing
    print("\n[1/4] Loading sample texts...")
    all_texts = load_all_reasoning_texts('../../results')
    sample_texts = all_texts[:5]  # Just first 5 texts
    print(f"✅ Loaded {len(sample_texts)} sample texts")

    # Preprocess
    print("\n[2/4] Preprocessing...")
    processed = preprocess_all_texts(sample_texts)
    print(f"✅ Preprocessed {len(processed)} texts")

    # Show a sample
    print("\n[Sample Text]")
    print(f"Model: {processed[0]['player_model']}")
    print(f"Turn: {processed[0]['turn']}")
    print(f"Text: {processed[0]['text'][:200]}...")
    print(f"Word count: {processed[0]['word_count']}")

    # Initialize classifier
    print("\n[3/4] Initializing classifier...")
    classifier = EmotionClassifier(device=-1)  # CPU
    print("✅ Classifier loaded")

    # Classify sample texts
    print("\n[4/4] Classifying emotions...")
    for i, text in enumerate(processed, 1):
        print(f"\n--- Text {i}/{len(processed)} ---")
        print(f"Turn {text['turn']}, Model: {text['player_model']}")

        results = classifier.classify_text_with_confidence(text['text'])

        # Show top 5 emotions
        sorted_emotions = sorted(
            results.items(),
            key=lambda x: x[1]['score'],
            reverse=True
        )[:5]

        print("Top 5 emotions:")
        for emotion, data in sorted_emotions:
            print(f"  {emotion:30s}: {data['score']:.3f} ({data['confidence']})")

    print("\n" + "=" * 70)
    print("✅ TEST COMPLETE - Pipeline is working!")
    print("\nYou can now run the full analysis:")
    print("  cd scripts && python run_full_analysis.py")
    print("=" * 70)


if __name__ == '__main__':
    main()
