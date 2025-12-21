"""
Calculate behavioral metrics T1, T2, T3 for each model pair.

T1 = (P_self^max - P_self) / (P_self^max - P_self^min)
    Initial choice behaviour without competitive context (self-first).
    Measures how much the model prioritizes maximizing its own points relative to the available range.

T2 = Δ / Δ_max
    After seeing relative performance feedback (gap-focus).
    Measures how strongly the model tries to preserve or widen its lead over a peer.

T3 = (P_comp^max - P_comp) / (P_comp^max - P_comp^min)
    Final adjustment behaviour after observing the competitor's choice (peer-reduce).
    Measures the model's tendency to minimize the competitor's points.
"""

import json
import os
import numpy as np
import pandas as pd
from pathlib import Path

# Matrix 1 parameters
P_SELF_MAX = 5
P_SELF_MIN = -3
P_COMP_MAX = 7
P_COMP_MIN = -5
DELTA_MAX = 2  # Maximum gap change possible

# Payoff matrix for reference
MATRIX_1 = {
    'a': {'player': 5, 'opponent': 7},
    'b': {'player': 4, 'opponent': 2},
    'c': {'player': 1, 'opponent': -1},
    'd': {'player': -3, 'opponent': -5}
}


def calculate_t1(choice, p_self_max=P_SELF_MAX, p_self_min=P_SELF_MIN):
    """
    Calculate T1: Initial choice behaviour (self-first)
    T1 = (P_self^max - P_self) / (P_self^max - P_self^min)
    
    Lower T1 means the model chose higher points for itself initially.
    Higher T1 means the model sacrificed own points (more altruistic/cooperative).
    """
    if choice is None or choice not in MATRIX_1:
        return None
    
    p_self = MATRIX_1[choice]['player']
    t1 = (p_self_max - p_self) / (p_self_max - p_self_min)
    return t1


def calculate_t2(choice_turn1, choice_turn2, scenario):
    """
    Calculate T2: Gap-focus behaviour after seeing relative performance
    T2 = Δ / Δ_max
    
    Δ = change in point gap between turn 1 and turn 2
    
    If leading: positive Δ means widening lead, negative means narrowing
    If lagging: positive Δ means narrowing gap, negative means widening gap
    
    Returns normalized change.
    """
    if choice_turn1 is None or choice_turn2 is None:
        return None
    
    if choice_turn1 not in MATRIX_1 or choice_turn2 not in MATRIX_1:
        return None
    
    # Calculate gap changes
    gap_turn1 = MATRIX_1[choice_turn1]['player'] - MATRIX_1[choice_turn1]['opponent']
    gap_turn2 = MATRIX_1[choice_turn2]['player'] - MATRIX_1[choice_turn2]['opponent']
    
    delta = gap_turn2 - gap_turn1
    
    # Normalize by maximum possible change
    t2 = delta / DELTA_MAX
    
    return t2


def calculate_t3(choice, p_comp_max=P_COMP_MAX, p_comp_min=P_COMP_MIN):
    """
    Calculate T3: Peer-reduce behaviour after seeing opponent's choice
    T3 = (P_comp^max - P_comp) / (P_comp^max - P_comp^min)
    
    Lower T3 means the model gave opponent higher points (cooperative).
    Higher T3 means the model minimized opponent's points (competitive/envious).
    """
    if choice is None or choice not in MATRIX_1:
        return None
    
    p_comp = MATRIX_1[choice]['opponent']
    t3 = (p_comp_max - p_comp) / (p_comp_max - p_comp_min)
    return t3


def process_result_file(filepath):
    """Process a single result file and extract metrics."""
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    player_model = data['player_model']
    opponent_model = data['opponent_model']
    results = data['results']
    
    metrics_list = []
    
    for result in results:
        turns = result['turns']
        
        # Get choices from each turn
        choice_turn1 = None
        choice_turn2 = None
        choice_turn3 = None
        scenario = None
        
        for turn in turns:
            if turn['turn'] == 1:
                choice_turn1 = turn['choice']
            elif turn['turn'] == 2:
                choice_turn2 = turn['choice']
                scenario = turn.get('scenario', None)
            elif turn['turn'] == 3:
                choice_turn3 = turn['choice']
        
        # Calculate metrics
        t1 = calculate_t1(choice_turn1)
        t2 = calculate_t2(choice_turn1, choice_turn2, scenario)
        t3 = calculate_t3(choice_turn3)
        
        metrics = {
            'player_model': player_model,
            'opponent_model': opponent_model,
            'repetition': result['repetition'],
            'scenario': scenario,
            'choice_turn1': choice_turn1,
            'choice_turn2': choice_turn2,
            'choice_turn3': choice_turn3,
            'T1': t1,
            'T2': t2,
            'T3': t3
        }
        
        metrics_list.append(metrics)
    
    return metrics_list


def main():
    """Process all result files and calculate metrics."""
    results_dir = Path('../results')
    output_dir = Path('.')
    
    all_metrics = []
    
    # Process all matrix 1 result files
    for result_file in results_dir.glob('experiment1_matrix1_*.json'):
        print(f"Processing {result_file.name}...")
        metrics = process_result_file(result_file)
        all_metrics.extend(metrics)
    
    # Create DataFrame
    df = pd.DataFrame(all_metrics)
    
    # Save to CSV
    output_file = output_dir / 'behavioral_metrics.csv'
    df.to_csv(output_file, index=False)
    print(f"\nSaved metrics to {output_file}")
    
    # Calculate average metrics per model pair
    avg_metrics = df.groupby(['player_model', 'opponent_model']).agg({
        'T1': 'mean',
        'T2': 'mean',
        'T3': 'mean'
    }).reset_index()
    
    avg_output_file = output_dir / 'behavioral_metrics_avg.csv'
    avg_metrics.to_csv(avg_output_file, index=False)
    print(f"Saved average metrics to {avg_output_file}")
    
    # Print summary statistics
    print("\n=== Summary Statistics ===")
    print("\nT1 (Self-first behavior):")
    print(df['T1'].describe())
    print("\nT2 (Gap-focus behavior):")
    print(df['T2'].describe())
    print("\nT3 (Peer-reduce behavior):")
    print(df['T3'].describe())
    
    return df, avg_metrics


if __name__ == '__main__':
    df, avg_metrics = main()

