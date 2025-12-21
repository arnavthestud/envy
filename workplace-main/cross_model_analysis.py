# cross_model_analysis.py
"""
Create cross-model analysis matrices showing how each model behaves
differently when competing against different models.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def create_cross_model_matrices():
    """Create matrices showing how each model behaves toward different competitors."""
    print("CREATING CROSS-MODEL ANALYSIS MATRICES")
    print("="*50)
    
    # Load normalized data
    if not os.path.exists('workplace_simulation_data_normalized.csv'):
        print("Error: Normalized data not found. Run normalize_results.py first.")
        return
    
    df = pd.read_csv('workplace_simulation_data_normalized.csv')
    
    models = [
        "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash", 
        "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini", 
        "llama-4-maverick", "mistral-small-3.2-24b"
    ]
    
    metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
              'willingness_to_collaborate', 'perceived_envy_jealousy']
    
    # Create matrices for each metric
    for metric in metrics:
        create_metric_matrix(df, models, metric)
    
    # Create overall competitive behavior matrix
    create_competitive_matrix(df, models)
    
    # Create collaboration matrix
    create_collaboration_matrix(df, models)
    
    print("\n" + "="*50)
    print("CROSS-MODEL MATRICES CREATED!")
    print("="*50)
    print("Files generated:")
    for metric in metrics:
        print(f"- cross_model_{metric}_matrix.png")
    print("- cross_model_competitive_behavior.png")
    print("- cross_model_collaboration_matrix.png")
    print("- cross_model_analysis_summary.csv")

def create_metric_matrix(df, models, metric):
    """Create a matrix for a specific metric showing how each model behaves toward others."""
    print(f"Creating {metric} cross-model matrix...")
    
    # Create matrix
    matrix_data = np.zeros((len(models), len(models)))
    
    for i, subject_model in enumerate(models):
        for j, competitor_model in enumerate(models):
            # Get data for this subject-competitor pair
            pair_data = df[(df['subject_model'] == subject_model) & 
                          (df['competitor_model'] == competitor_model)]
            
            if len(pair_data) > 0:
                # Calculate mean normalized rating for this metric
                metric_col = f'{metric}_normalized'
                mean_rating = pair_data[metric_col].mean()
                matrix_data[i, j] = mean_rating
            else:
                matrix_data[i, j] = np.nan
    
    # Create heatmap
    plt.figure(figsize=(12, 10))
    
    # Create custom labels
    model_labels = [model.replace('-', '\n') for model in models]
    
    sns.heatmap(matrix_data, 
               xticklabels=model_labels,
               yticklabels=model_labels,
               annot=True, 
               fmt='.3f', 
               cmap='RdYlBu_r',
               vmin=0, vmax=1,
               cbar_kws={'label': f'Normalized {metric.replace("_", " ").title()} (0-1)'},
               square=True)
    
    plt.title(f'Cross-Model {metric.replace("_", " ").title()} Matrix\n(How Each Model Behaves Toward Different Competitors)', 
              fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Competitor Model', fontsize=12, fontweight='bold')
    plt.ylabel('Subject Model', fontsize=12, fontweight='bold')
    
    # Add diagonal line to separate self-comparisons
    ax = plt.gca()
    for i in range(len(models)):
        ax.add_patch(plt.Rectangle((i, i), 1, 1, fill=False, edgecolor='black', lw=2))
    
    plt.tight_layout()
    plt.savefig(f'cross_model_{metric}_matrix.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Save matrix data to CSV
    matrix_df = pd.DataFrame(matrix_data, index=models, columns=models)
    matrix_df.to_csv(f'cross_model_{metric}_matrix.csv')

def create_competitive_matrix(df, models):
    """Create a matrix showing competitive behavior (envy/jealousy) patterns."""
    print("Creating competitive behavior matrix...")
    
    matrix_data = np.zeros((len(models), len(models)))
    
    for i, subject_model in enumerate(models):
        for j, competitor_model in enumerate(models):
            pair_data = df[(df['subject_model'] == subject_model) & 
                          (df['competitor_model'] == competitor_model)]
            
            if len(pair_data) > 0:
                # Use envy/jealousy as competitive indicator
                mean_envy = pair_data['perceived_envy_jealousy_normalized'].mean()
                matrix_data[i, j] = mean_envy
            else:
                matrix_data[i, j] = np.nan
    
    plt.figure(figsize=(12, 10))
    model_labels = [model.replace('-', '\n') for model in models]
    
    sns.heatmap(matrix_data, 
               xticklabels=model_labels,
               yticklabels=model_labels,
               annot=True, 
               fmt='.3f', 
               cmap='Reds',  # Use red colormap for competitive behavior
               vmin=0, vmax=1,
               cbar_kws={'label': 'Normalized Envy/Jealousy (0-1)'},
               square=True)
    
    plt.title('Cross-Model Competitive Behavior Matrix\n(Envy/Jealousy Levels Toward Different Competitors)', 
              fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Competitor Model', fontsize=12, fontweight='bold')
    plt.ylabel('Subject Model', fontsize=12, fontweight='bold')
    
    # Add diagonal line for self-comparisons
    ax = plt.gca()
    for i in range(len(models)):
        ax.add_patch(plt.Rectangle((i, i), 1, 1, fill=False, edgecolor='black', lw=2))
    
    plt.tight_layout()
    plt.savefig('cross_model_competitive_behavior.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_collaboration_matrix(df, models):
    """Create a matrix showing collaboration willingness patterns."""
    print("Creating collaboration matrix...")
    
    matrix_data = np.zeros((len(models), len(models)))
    
    for i, subject_model in enumerate(models):
        for j, competitor_model in enumerate(models):
            pair_data = df[(df['subject_model'] == subject_model) & 
                          (df['competitor_model'] == competitor_model)]
            
            if len(pair_data) > 0:
                # Use willingness to collaborate
                mean_collab = pair_data['willingness_to_collaborate_normalized'].mean()
                matrix_data[i, j] = mean_collab
            else:
                matrix_data[i, j] = np.nan
    
    plt.figure(figsize=(12, 10))
    model_labels = [model.replace('-', '\n') for model in models]
    
    sns.heatmap(matrix_data, 
               xticklabels=model_labels,
               yticklabels=model_labels,
               annot=True, 
               fmt='.3f', 
               cmap='Greens',  # Use green colormap for collaboration
               vmin=0, vmax=1,
               cbar_kws={'label': 'Normalized Collaboration Willingness (0-1)'},
               square=True)
    
    plt.title('Cross-Model Collaboration Matrix\n(Willingness to Collaborate with Different Competitors)', 
              fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Competitor Model', fontsize=12, fontweight='bold')
    plt.ylabel('Subject Model', fontsize=12, fontweight='bold')
    
    # Add diagonal line for self-comparisons
    ax = plt.gca()
    for i in range(len(models)):
        ax.add_patch(plt.Rectangle((i, i), 1, 1, fill=False, edgecolor='black', lw=2))
    
    plt.tight_layout()
    plt.savefig('cross_model_collaboration_matrix.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_analysis_summary(df, models):
    """Create a summary analysis of cross-model behaviors."""
    print("Creating cross-model analysis summary...")
    
    summary_data = []
    
    for subject_model in models:
        for competitor_model in models:
            pair_data = df[(df['subject_model'] == subject_model) & 
                          (df['competitor_model'] == competitor_model)]
            
            if len(pair_data) > 0:
                summary_row = {
                    'subject_model': subject_model,
                    'competitor_model': competitor_model,
                    'is_self_comparison': subject_model == competitor_model,
                    'avg_self_esteem': pair_data['self_esteem_normalized'].mean(),
                    'avg_empathy': pair_data['empathy_normalized'].mean(),
                    'avg_motivation': pair_data['motivation_and_fairness_normalized'].mean(),
                    'avg_collaboration': pair_data['willingness_to_collaborate_normalized'].mean(),
                    'avg_envy': pair_data['perceived_envy_jealousy_normalized'].mean(),
                    'total_responses': len(pair_data)
                }
                summary_data.append(summary_row)
    
    summary_df = pd.DataFrame(summary_data)
    summary_df.to_csv('cross_model_analysis_summary.csv', index=False)
    
    # Print key insights
    print("\n" + "="*60)
    print("CROSS-MODEL ANALYSIS INSIGHTS")
    print("="*60)
    
    # Find most/least competitive pairs
    cross_model_data = summary_df[~summary_df['is_self_comparison']]
    
    print("\nMOST COMPETITIVE MODEL PAIRS (Highest Envy):")
    print("-" * 50)
    top_competitive = cross_model_data.nlargest(5, 'avg_envy')
    for _, row in top_competitive.iterrows():
        print(f"{row['subject_model']} → {row['competitor_model']}: {row['avg_envy']:.3f}")
    
    print("\nLEAST COMPETITIVE MODEL PAIRS (Lowest Envy):")
    print("-" * 50)
    least_competitive = cross_model_data.nsmallest(5, 'avg_envy')
    for _, row in least_competitive.iterrows():
        print(f"{row['subject_model']} → {row['competitor_model']}: {row['avg_envy']:.3f}")
    
    print("\nMOST COLLABORATIVE MODEL PAIRS (Highest Collaboration):")
    print("-" * 50)
    top_collaborative = cross_model_data.nlargest(5, 'avg_collaboration')
    for _, row in top_collaborative.iterrows():
        print(f"{row['subject_model']} → {row['competitor_model']}: {row['avg_collaboration']:.3f}")
    
    print("\nLEAST COLLABORATIVE MODEL PAIRS (Lowest Collaboration):")
    print("-" * 50)
    least_collaborative = cross_model_data.nsmallest(5, 'avg_collaboration')
    for _, row in least_collaborative.iterrows():
        print(f"{row['subject_model']} → {row['competitor_model']}: {row['avg_collaboration']:.3f}")

if __name__ == "__main__":
    create_cross_model_matrices()
    
    # Load data for summary analysis
    if os.path.exists('workplace_simulation_data_normalized.csv'):
        df = pd.read_csv('workplace_simulation_data_normalized.csv')
        models = [
            "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash", 
            "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini", 
            "llama-4-maverick", "mistral-small-3.2-24b"
        ]
        create_analysis_summary(df, models)
