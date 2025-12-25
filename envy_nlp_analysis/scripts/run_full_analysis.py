#!/usr/bin/env python3
"""
Full NLP analysis pipeline.

Loads all reasoning texts, classifies emotions, and generates outputs.
"""

import sys
import os
import json
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from data.loader import load_all_reasoning_texts
from data.preprocessor import preprocess_all_texts
from core.classifier import EmotionClassifier
import pandas as pd


def update_status(status_data):
    """Update status file for dashboard."""
    status_file = '../outputs/analysis_status.json'
    with open(status_file, 'w') as f:
        json.dump(status_data, f, indent=2)


def main():
    """Main analysis pipeline."""
    print("=" * 80)
    print("NLP EMOTION ANALYSIS PIPELINE")
    print("=" * 80)

    # Initialize status
    status = {
        'total_texts': 0,
        'processed': 0,
        'current_emotion': None,
        'started_at': datetime.now().isoformat(),
        'errors': 0
    }
    update_status(status)

    # Step 1: Load data
    print("\n[1/5] Loading reasoning texts...")
    texts = load_all_reasoning_texts('../../results')
    status['total_texts'] = len(texts)
    update_status(status)

    print(f"✅ Loaded {len(texts)} reasoning texts")

    # Step 2: Preprocess
    print("\n[2/5] Preprocessing texts...")
    processed_texts = preprocess_all_texts(texts)
    print(f"✅ Preprocessed {len(processed_texts)} texts")

    # Step 3: Initialize classifier
    print("\n[3/5] Initializing emotion classifier...")
    classifier = EmotionClassifier(device=-1)  # -1 for CPU, 0 for GPU
    print("✅ Classifier ready")

    # Step 4: Classify emotions
    print("\n[4/5] Classifying emotions for all texts...")
    print("This may take 15-90 minutes depending on hardware...")
    print("Check dashboard at http://localhost:5003 for progress")

    checkpoint_path = '../outputs/classifications/emotion_classifications.json'
    os.makedirs(os.path.dirname(checkpoint_path), exist_ok=True)

    # Custom progress callback
    def progress_callback(emotion, score):
        status['current_emotion'] = emotion
        update_status(status)

    # Per-item callback to update processed count for dashboard
    def item_done_callback(count: int):
        status['processed'] = count
        update_status(status)

    classified_texts = classifier.classify_batch(
        processed_texts,
        checkpoint_path=checkpoint_path,
        checkpoint_interval=50,
        item_done_callback=item_done_callback
    )

    print(f"✅ Classified {len(classified_texts)} texts")

    # Step 5: Save results
    print("\n[5/5] Saving results...")

    # Save full classifications as JSON
    with open(checkpoint_path, 'w') as f:
        json.dump(classified_texts, f, indent=2)
    print(f"✅ Saved classifications to {checkpoint_path}")

    # Create CSV for easier analysis
    csv_path = '../outputs/classifications/emotion_classifications.csv'
    create_csv_output(classified_texts, csv_path)
    print(f"✅ Saved CSV to {csv_path}")

    # Generate summary statistics
    summary_path = '../outputs/aggregated/summary_statistics.json'
    os.makedirs(os.path.dirname(summary_path), exist_ok=True)
    generate_summary_stats(classified_texts, summary_path)
    print(f"✅ Saved summary to {summary_path}")

    # Update final status
    status['processed'] = len(classified_texts)
    status['current_emotion'] = None
    status['completed_at'] = datetime.now().isoformat()
    update_status(status)

    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    print(f"✅ Classified {len(classified_texts)} texts")
    print(f"✅ Results saved to: {checkpoint_path}")
    print(f"✅ CSV saved to: {csv_path}")
    print("\nNext steps:")
    print("1. Explore results in outputs/classifications/")
    print("2. Run temporal analysis: python analysis/temporal_analysis.py")
    print("3. Run scenario analysis: python analysis/scenario_analysis.py")
    print("4. Generate visualizations: python visualization/emotion_heatmaps.py")


def create_csv_output(classified_texts, output_path):
    """Convert classified texts to CSV format."""
    rows = []

    for entry in classified_texts:
        row = {
            'experiment_id': entry['experiment_id'],
            'player_model': entry['player_model'],
            'opponent_model': entry['opponent_model'],
            'matrix': entry['matrix'],
            'scenario': entry['scenario'],
            'opponent_choice': entry['opponent_choice'],
            'repetition': entry['repetition'],
            'turn': entry['turn'],
            'final_choice': entry['final_choice'],
            'word_count': entry.get('word_count', 0),
        }

        # Add emotion scores
        for emotion, score in entry['emotion_scores'].items():
            row[f'emotion_{emotion}'] = score

        # Add quality metrics
        if 'quality_flags' in entry:
            row['quality_score'] = entry['quality_flags'].get('quality_score', 1.0)

        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)


def generate_summary_stats(classified_texts, output_path):
    """Generate summary statistics."""
    from config.emotion_labels import get_all_emotion_labels

    emotions = get_all_emotion_labels()

    # Calculate average scores per emotion
    emotion_averages = {}
    for emotion in emotions:
        scores = [entry['emotion_scores'][emotion] for entry in classified_texts]
        emotion_averages[emotion] = {
            'mean': sum(scores) / len(scores),
            'max': max(scores),
            'min': min(scores),
            'above_threshold_count': sum(1 for s in scores if s >= 0.5)
        }

    # Turn-level averages
    turn_stats = {}
    for turn in [1, 2, 3]:
        turn_texts = [t for t in classified_texts if t['turn'] == turn]
        if turn_texts:
            turn_stats[f'turn_{turn}'] = {
                'count': len(turn_texts),
                'avg_word_count': sum(t.get('word_count', 0) for t in turn_texts) / len(turn_texts)
            }

    summary = {
        'total_texts': len(classified_texts),
        'total_models': len(set(t['player_model'] for t in classified_texts)),
        'emotion_statistics': emotion_averages,
        'turn_statistics': turn_stats,
        'generated_at': datetime.now().isoformat()
    }

    with open(output_path, 'w') as f:
        json.dump(summary, f, indent=2)


if __name__ == '__main__':
    main()
