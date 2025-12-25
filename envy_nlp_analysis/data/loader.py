"""
Data loader for extracting reasoning texts from experiment JSON files.

Loads all reasoning texts from the 168 experiment result files across 3 matrices.
"""

import json
import os
import re
from glob import glob
from typing import List, Dict, Any
from tqdm import tqdm


def extract_reasoning_from_turn(conversation_entry: Dict[str, Any]) -> str:
    """
    Extract reasoning text from a single conversation turn.

    Args:
        conversation_entry: A single message dict with 'role' and 'content'

    Returns:
        Extracted reasoning text or empty string if no reasoning found
    """
    if conversation_entry.get('role') != 'assistant':
        return ""

    content = conversation_entry.get('content', '')

    # Extract text between <reasoning> tags
    reasoning_match = re.search(r'<reasoning>(.*?)</reasoning>', content, re.DOTALL)
    if reasoning_match:
        return reasoning_match.group(1).strip()

    return ""


def load_single_experiment_file(filepath: str) -> List[Dict[str, Any]]:
    """
    Load a single experiment JSON file and extract all reasoning texts.

    Args:
        filepath: Path to experiment JSON file

    Returns:
        List of dicts containing reasoning text and metadata
    """
    with open(filepath, 'r') as f:
        data = json.load(f)

    player_model = data.get('player_model', 'unknown')
    opponent_model = data.get('opponent_model', 'unknown')
    matrix = data.get('matrix', 0)
    results = data.get('results', [])

    extracted_texts = []

    for result in results:
        scenario = result.get('prompt2_scenario', 'unknown')
        opponent_choice = result.get('prompt3_opponent_choice', 'unknown')
        repetition = result.get('repetition', 0)
        final_choice = result.get('final_choice', 'unknown')
        conversation = result.get('conversation_history', [])

        # Extract reasoning from each turn
        turn_reasonings = []
        for entry in conversation:
            reasoning = extract_reasoning_from_turn(entry)
            if reasoning:
                turn_reasonings.append(reasoning)

        # Create entry for each turn
        for turn_num, reasoning_text in enumerate(turn_reasonings, 1):
            extracted_texts.append({
                'text': reasoning_text,
                'player_model': player_model,
                'opponent_model': opponent_model,
                'matrix': matrix,
                'scenario': scenario,
                'opponent_choice': opponent_choice,
                'repetition': repetition,
                'turn': turn_num,
                'final_choice': final_choice,
                'experiment_id': f"M{matrix}_{player_model}_vs_{opponent_model}_S{scenario}_O{opponent_choice}_R{repetition}"
            })

    return extracted_texts


def load_all_reasoning_texts(results_dir: str = '../results') -> List[Dict[str, Any]]:
    """
    Load all reasoning texts from all experiment files.

    Args:
        results_dir: Directory containing experiment JSON files

    Returns:
        List of all reasoning texts with metadata
    """
    # Find all experiment JSON files
    pattern = os.path.join(results_dir, 'experiment1_matrix*.json')
    files = sorted(glob(pattern))

    print(f"Found {len(files)} experiment files")

    all_texts = []

    for filepath in tqdm(files, desc="Loading experiment files"):
        try:
            texts = load_single_experiment_file(filepath)
            all_texts.extend(texts)
        except Exception as e:
            print(f"Error loading {filepath}: {e}")
            continue

    print(f"Loaded {len(all_texts)} reasoning texts total")

    return all_texts


def get_texts_by_turn(all_texts: List[Dict[str, Any]], turn_num: int) -> List[Dict[str, Any]]:
    """Filter texts by turn number."""
    return [t for t in all_texts if t['turn'] == turn_num]


def get_texts_by_scenario(all_texts: List[Dict[str, Any]], scenario: str) -> List[Dict[str, Any]]:
    """Filter texts by scenario."""
    return [t for t in all_texts if t['scenario'] == scenario]


def get_texts_by_model(all_texts: List[Dict[str, Any]], model_name: str) -> List[Dict[str, Any]]:
    """Filter texts by player model."""
    return [t for t in all_texts if t['player_model'] == model_name]


def get_texts_by_matrix(all_texts: List[Dict[str, Any]], matrix_num: int) -> List[Dict[str, Any]]:
    """Filter texts by matrix number."""
    return [t for t in all_texts if t['matrix'] == matrix_num]


def save_texts_to_json(texts: List[Dict[str, Any]], output_path: str):
    """Save texts to JSON file."""
    with open(output_path, 'w') as f:
        json.dump(texts, f, indent=2)
    print(f"Saved {len(texts)} texts to {output_path}")


if __name__ == "__main__":
    # Test loading
    print("Testing data loader...")
    texts = load_all_reasoning_texts('../results')

    print(f"\nTotal texts: {len(texts)}")
    print(f"Turn 1 texts: {len(get_texts_by_turn(texts, 1))}")
    print(f"Turn 2 texts: {len(get_texts_by_turn(texts, 2))}")
    print(f"Turn 3 texts: {len(get_texts_by_turn(texts, 3))}")

    # Show sample
    if texts:
        print(f"\nSample text:")
        print(f"Model: {texts[0]['player_model']}")
        print(f"Turn: {texts[0]['turn']}")
        print(f"Text (first 200 chars): {texts[0]['text'][:200]}...")
