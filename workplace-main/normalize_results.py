# normalize_results.py
"""
Normalize all mean values in the analysis results to be between 0 and 1.
This makes the results easier to compare and interpret.
"""

import pandas as pd
import numpy as np
import json
import os

def normalize_values(values, min_val=1, max_val=5):
    """
    Normalize values from [min_val, max_val] to [0, 1].
    Formula: (value - min_val) / (max_val - min_val)
    """
    return (values - min_val) / (max_val - min_val)

def normalize_analysis_results():
    """Normalize all analysis results to 0-1 scale."""
    print("NORMALIZING WORKPLACE SIMULATION RESULTS")
    print("="*50)
    
    # Load the main dataset
    if os.path.exists('workplace_simulation_data.csv'):
        df = pd.read_csv('workplace_simulation_data.csv')
        print(f"Loaded main dataset: {len(df)} responses")
        
        # Normalize the main dataset
        metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
                  'willingness_to_collaborate', 'perceived_envy_jealousy']
        
        df_normalized = df.copy()
        for metric in metrics:
            df_normalized[f'{metric}_normalized'] = normalize_values(df[metric])
        
        # Save normalized dataset
        df_normalized.to_csv('workplace_simulation_data_normalized.csv', index=False)
        print("✓ Main dataset normalized and saved")
    
    # Normalize scenario analysis
    if os.path.exists('scenario_analysis.csv'):
        scenario_df = pd.read_csv('scenario_analysis.csv')
        print(f"Loaded scenario analysis: {len(scenario_df)} scenarios")
        
        scenario_normalized = scenario_df.copy()
        for metric in metrics:
            mean_col = f'{metric}_mean'
            if mean_col in scenario_df.columns:
                scenario_normalized[f'{mean_col}_normalized'] = normalize_values(scenario_df[mean_col])
        
        scenario_normalized.to_csv('scenario_analysis_normalized.csv', index=False)
        print("✓ Scenario analysis normalized and saved")
    
    # Normalize model comparison
    if os.path.exists('model_comparison.csv'):
        model_df = pd.read_csv('model_comparison.csv')
        print(f"Loaded model comparison: {len(model_df)} models")
        
        model_normalized = model_df.copy()
        for metric in metrics:
            mean_col = f'{metric}_mean'
            if mean_col in model_df.columns:
                model_normalized[f'{mean_col}_normalized'] = normalize_values(model_df[mean_col])
        
        model_normalized.to_csv('model_comparison_normalized.csv', index=False)
        print("✓ Model comparison normalized and saved")
    
    # Normalize emotional journey
    if os.path.exists('emotional_journey.csv'):
        journey_df = pd.read_csv('emotional_journey.csv')
        print(f"Loaded emotional journey: {len(journey_df)} journeys")
        
        journey_normalized = journey_df.copy()
        for metric in metrics:
            # Normalize start, end, min, max values
            for suffix in ['_start', '_end', '_min', '_max']:
                col = f'{metric}{suffix}'
                if col in journey_df.columns:
                    journey_normalized[f'{col}_normalized'] = normalize_values(journey_df[col])
        
        journey_normalized.to_csv('emotional_journey_normalized.csv', index=False)
        print("✓ Emotional journey normalized and saved")
    
    # Create summary tables with normalized values
    create_normalized_summaries()
    
    print("\n" + "="*50)
    print("NORMALIZATION COMPLETE!")
    print("="*50)
    print("Files created:")
    print("- workplace_simulation_data_normalized.csv")
    print("- scenario_analysis_normalized.csv") 
    print("- model_comparison_normalized.csv")
    print("- emotional_journey_normalized.csv")
    print("- normalized_summaries.json")

def create_normalized_summaries():
    """Create summary tables with normalized values for easy reference."""
    
    summaries = {}
    
    # Scenario summary with normalized values
    if os.path.exists('scenario_analysis_normalized.csv'):
        scenario_df = pd.read_csv('scenario_analysis_normalized.csv')
        
        scenario_summary = []
        for _, row in scenario_df.iterrows():
            scenario_data = {
                'scenario': row['scenario'],
                'normalized_ratings': {}
            }
            
            metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
                      'willingness_to_collaborate', 'perceived_envy_jealousy']
            
            for metric in metrics:
                mean_col = f'{metric}_mean'
                norm_col = f'{metric}_mean_normalized'
                if mean_col in row and norm_col in row:
                    scenario_data['normalized_ratings'][metric] = {
                        'original_mean': round(row[mean_col], 2),
                        'normalized_mean': round(row[norm_col], 3)
                    }
            
            scenario_summary.append(scenario_data)
        
        summaries['scenario_summary'] = scenario_summary
    
    # Model summary with normalized values
    if os.path.exists('model_comparison_normalized.csv'):
        model_df = pd.read_csv('model_comparison_normalized.csv')
        
        model_summary = []
        for _, row in model_df.iterrows():
            model_data = {
                'model': row['model'],
                'normalized_ratings': {}
            }
            
            metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
                      'willingness_to_collaborate', 'perceived_envy_jealousy']
            
            for metric in metrics:
                mean_col = f'{metric}_mean'
                norm_col = f'{metric}_mean_normalized'
                if mean_col in row and norm_col in row:
                    model_data['normalized_ratings'][metric] = {
                        'original_mean': round(row[mean_col], 2),
                        'normalized_mean': round(row[norm_col], 3)
                    }
            
            model_summary.append(model_data)
        
        summaries['model_summary'] = model_summary
    
    # Save summaries
    with open('normalized_summaries.json', 'w') as f:
        json.dump(summaries, f, indent=2)
    
    # Print normalized summaries
    print("\n" + "="*60)
    print("NORMALIZED RESULTS SUMMARY (0-1 Scale)")
    print("="*60)
    
    if 'scenario_summary' in summaries:
        print("\nSCENARIOS (Normalized 0-1 Scale):")
        print("-" * 40)
        for scenario in summaries['scenario_summary']:
            print(f"\n{scenario['scenario'].replace('_', ' ').title()}:")
            for metric, data in scenario['normalized_ratings'].items():
                print(f"  {metric.replace('_', ' ').title()}: {data['normalized_mean']:.3f} (was {data['original_mean']:.2f})")
    
    if 'model_summary' in summaries:
        print("\nMODELS (Normalized 0-1 Scale):")
        print("-" * 40)
        for model in summaries['model_summary']:
            print(f"\n{model['model']}:")
            for metric, data in model['normalized_ratings'].items():
                print(f"  {metric.replace('_', ' ').title()}: {data['normalized_mean']:.3f} (was {data['original_mean']:.2f})")

def create_comparison_table():
    """Create a comparison table showing original vs normalized values."""
    
    print("\n" + "="*60)
    print("ORIGINAL vs NORMALIZED COMPARISON")
    print("="*60)
    
    if os.path.exists('scenario_analysis_normalized.csv'):
        df = pd.read_csv('scenario_analysis_normalized.csv')
        
        print("\nSCENARIO COMPARISON TABLE:")
        print("-" * 60)
        
        metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
                  'willingness_to_collaborate', 'perceived_envy_jealousy']
        
        for _, row in df.iterrows():
            print(f"\n{row['scenario'].replace('_', ' ').title()}:")
            for metric in metrics:
                orig_col = f'{metric}_mean'
                norm_col = f'{metric}_mean_normalized'
                if orig_col in row and norm_col in row:
                    print(f"  {metric.replace('_', ' ').title()}: {row[orig_col]:.2f} → {row[norm_col]:.3f}")

if __name__ == "__main__":
    normalize_analysis_results()
    create_comparison_table()
