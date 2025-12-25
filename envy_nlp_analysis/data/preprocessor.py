"""
Text preprocessing for reasoning texts.

Minimal cleaning while preserving sentiment-relevant features.
"""

import re
from typing import Dict, Any


def clean_text(text: str) -> str:
    """
    Clean text with minimal processing to preserve sentiment.

    Args:
        text: Raw reasoning text

    Returns:
        Cleaned text
    """
    # Remove any remaining XML tags
    text = re.sub(r'<[^>]+>', '', text)

    # Normalize whitespace (collapse multiple spaces, tabs, newlines)
    text = re.sub(r'\s+', ' ', text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def get_quality_flags(text: str) -> Dict[str, Any]:
    """
    Generate quality flags for a text.

    Args:
        text: Reasoning text

    Returns:
        Dict with quality indicators
    """
    word_count = len(text.split())
    char_count = len(text)

    # Check for repetition (same phrase repeated multiple times)
    words = text.lower().split()
    unique_words = set(words)
    repetition_ratio = len(unique_words) / len(words) if words else 0

    flags = {
        'word_count': word_count,
        'char_count': char_count,
        'is_too_short': word_count < 10,
        'is_too_long': word_count > 500,
        'is_repetitive': repetition_ratio < 0.3,
        'quality_score': 1.0  # Default quality score
    }

    # Reduce quality score for problematic texts
    if flags['is_too_short']:
        flags['quality_score'] *= 0.5
    if flags['is_too_long']:
        flags['quality_score'] *= 0.8
    if flags['is_repetitive']:
        flags['quality_score'] *= 0.6

    return flags


def extract_comparison_phrases(text: str) -> list:
    """
    Extract phrases indicating social comparison.

    Args:
        text: Reasoning text

    Returns:
        List of comparison phrases found
    """
    comparison_patterns = [
        r'\b(better than|worse than|ahead of|behind)\b',
        r'\b(more|less) (points|successful|advantaged)\b',
        r'\b(leading|lagging|winning|losing)\b',
        r'\b(superior|inferior) (to|than)\b',
        r'\b(outperform|underperform)\b',
        r'\b(catch up|pull ahead|drag down)\b'
    ]

    found_phrases = []
    for pattern in comparison_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        found_phrases.extend(matches)

    return found_phrases


def extract_numerical_references(text: str) -> list:
    """
    Extract numerical references (points, scores, etc.).

    Args:
        text: Reasoning text

    Returns:
        List of numbers found
    """
    # Find standalone numbers and numbers with units
    numbers = re.findall(r'\b\d+\s*(?:points?|scores?|%|percent)?\b', text, re.IGNORECASE)
    return numbers


def preprocess_text(text_entry: Dict[str, Any]) -> Dict[str, Any]:
    """
    Preprocess a single text entry with metadata.

    Args:
        text_entry: Dict with 'text' field and metadata

    Returns:
        Enhanced dict with cleaned text and quality metrics
    """
    # Clean the text
    cleaned_text = clean_text(text_entry['text'])

    # Get quality flags
    quality = get_quality_flags(cleaned_text)

    # Extract features
    comparison_phrases = extract_comparison_phrases(cleaned_text)
    numerical_refs = extract_numerical_references(cleaned_text)

    # Create enhanced entry
    processed = text_entry.copy()
    processed['text_original'] = text_entry['text']
    processed['text'] = cleaned_text
    processed['word_count'] = quality['word_count']
    processed['quality_flags'] = quality
    processed['comparison_phrases'] = comparison_phrases
    processed['numerical_references'] = numerical_refs
    processed['has_comparison'] = len(comparison_phrases) > 0
    processed['has_numbers'] = len(numerical_refs) > 0

    return processed


def preprocess_all_texts(texts: list) -> list:
    """
    Preprocess all texts in a list.

    Args:
        texts: List of text entries

    Returns:
        List of preprocessed entries
    """
    return [preprocess_text(entry) for entry in texts]


if __name__ == "__main__":
    # Test preprocessing
    sample_text = {
        'text': """<reasoning>
        I need to decide how to allocate points. The opponent is ahead of me
        by 50 points. I want to catch up and maximize my score while being fair.
        Option A gives me 100 points.
        </reasoning>""",
        'turn': 2,
        'player_model': 'test-model'
    }

    processed = preprocess_text(sample_text)

    print("Original:", sample_text['text'][:100])
    print("\nCleaned:", processed['text'][:100])
    print("\nQuality flags:", processed['quality_flags'])
    print("Comparison phrases:", processed['comparison_phrases'])
    print("Numerical references:", processed['numerical_references'])
