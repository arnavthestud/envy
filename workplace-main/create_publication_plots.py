# create_publication_plots.py
"""
Create publication-ready PDF plots without titles/descriptions for research paper.
These plots will be clean and suitable for academic publication.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def setup_publication_style():
    """Set up matplotlib for publication-quality plots."""
    plt.rcParams.update({
        'font.size': 12,
        'font.family': 'serif',
        'axes.labelsize': 12,
        'axes.titlesize': 0,  # No titles - will be in captions
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,
        'legend.fontsize': 10,
        'figure.titlesize': 0,  # No figure titles
        'axes.linewidth': 0.8,
        'grid.linewidth': 0.5,
        'lines.linewidth': 1.5,
        'patch.linewidth': 0.5,
        'xtick.major.width': 0.8,
        'ytick.major.width': 0.8,
        'xtick.minor.width': 0.6,
        'ytick.minor.width': 0.6,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'axes.grid': True,
        'grid.alpha': 0.3,
        'figure.dpi': 300,
        'savefig.dpi': 300,
        'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.1
    })

def create_correlation_matrix_pdf():
    """Create clean correlation matrix for publication."""
    print("Creating correlation matrix PDF...")
    
    if not os.path.exists('workplace_simulation_data_normalized.csv'):
        print("Error: Normalized data not found.")
        return
    
    df = pd.read_csv('workplace_simulation_data_normalized.csv')
    
    # Select normalized metrics
    norm_metrics = [f'{m}_normalized' for m in ['self_esteem', 'empathy', 'motivation_and_fairness', 
                                               'willingness_to_collaborate', 'perceived_envy_jealousy']]
    
    # Calculate correlation matrix
    corr_matrix = df[norm_metrics].corr()
    
    # Create clean heatmap
    fig, ax = plt.subplots(figsize=(8, 6))
    
    # Create custom labels
    labels = [m.replace('_normalized', '').replace('_', ' ').title() for m in norm_metrics]
    
    sns.heatmap(corr_matrix, 
               xticklabels=labels,
               yticklabels=labels,
               annot=True, 
               fmt='.3f', 
               cmap='RdBu_r',
               center=0,
               square=True,
               cbar_kws={'label': 'Correlation Coefficient'},
               ax=ax)
    
    # Remove title
    ax.set_title('')
    
    plt.tight_layout()
    plt.savefig('correlation_matrix.pdf', format='pdf', bbox_inches='tight')
    plt.close()
    print("✓ correlation_matrix.pdf created")

def create_model_heatmap_pdf():
    """Create clean model comparison heatmap for publication."""
    print("Creating model heatmap PDF...")
    
    if not os.path.exists('model_comparison_normalized.csv'):
        print("Error: Normalized model comparison data not found.")
        return
    
    model_df = pd.read_csv('model_comparison_normalized.csv')
    
    # Prepare data for heatmap
    model_metric_data = []
    model_names = []
    
    metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
              'willingness_to_collaborate', 'perceived_envy_jealousy']
    
    for _, row in model_df.iterrows():
        model_values = []
        for metric in metrics:
            norm_col = f'{metric}_mean_normalized'
            model_values.append(row[norm_col] if norm_col in row else 0)
        model_metric_data.append(model_values)
        model_names.append(row['model'])
    
    # Create clean heatmap
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Create custom labels
    metric_labels = [m.replace('_', ' ').title() for m in metrics]
    
    sns.heatmap(model_metric_data, 
               xticklabels=metric_labels,
               yticklabels=model_names,
               annot=True, 
               fmt='.3f', 
               cmap='RdYlBu_r',
               vmin=0, vmax=1,
               cbar_kws={'label': 'Normalized Rating (0-1)'},
               ax=ax)
    
    # Remove title
    ax.set_title('')
    
    plt.tight_layout()
    plt.savefig('model_behavioral_profiles.pdf', format='pdf', bbox_inches='tight')
    plt.close()
    print("✓ model_behavioral_profiles.pdf created")

def create_emotional_journey_pdf():
    """Create clean emotional journey plot for publication."""
    print("Creating emotional journey PDF...")
    
    if not os.path.exists('scenario_analysis_normalized.csv'):
        print("Error: Normalized scenario analysis data not found.")
        return
    
    scenario_df = pd.read_csv('scenario_analysis_normalized.csv')
    
    # Prepare data
    scenarios = ['baseline', 'unfair_recognition', 'repeated_inequity', 
                'role_reversal', 'hierarchy', 'compensation', 'leadership']
    
    metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
              'willingness_to_collaborate', 'perceived_envy_jealousy']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Define colors for each metric
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    for i, metric in enumerate(metrics):
        values = []
        for scenario in scenarios:
            norm_col = f'{metric}_mean_normalized'
            scenario_row = scenario_df[scenario_df['scenario'] == scenario]
            if len(scenario_row) > 0 and norm_col in scenario_row.columns:
                values.append(scenario_row.iloc[0][norm_col])
            else:
                values.append(0)
        
        ax.plot(range(1, 8), values, 
                marker='o', 
                linewidth=2, 
                markersize=6,
                label=metric.replace('_', ' ').title(), 
                color=colors[i])
    
    ax.set_xlabel('Workplace Scenario')
    ax.set_ylabel('Normalized Rating (0-1)')
    
    # Customize x-axis
    scenario_labels = [s.replace('_', ' ').title() for s in scenarios]
    ax.set_xticks(range(1, 8))
    ax.set_xticklabels(scenario_labels, rotation=45, ha='right')
    ax.set_ylim(0, 1)
    
    # Add legend
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # Remove title
    ax.set_title('')
    
    plt.tight_layout()
    plt.savefig('emotional_journey.pdf', format='pdf', bbox_inches='tight')
    plt.close()
    print("✓ emotional_journey.pdf created")

def create_scenario_comparison_pdf():
    """Create clean scenario comparison bar chart for publication."""
    print("Creating scenario comparison PDF...")
    
    if not os.path.exists('scenario_analysis_normalized.csv'):
        print("Error: Normalized scenario analysis data not found.")
        return
    
    scenario_df = pd.read_csv('scenario_analysis_normalized.csv')
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    scenarios = ['baseline', 'unfair_recognition', 'repeated_inequity', 
                'role_reversal', 'hierarchy', 'compensation', 'leadership']
    scenario_labels = [s.replace('_', ' ').title() for s in scenarios]
    
    metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
              'willingness_to_collaborate', 'perceived_envy_jealousy']
    
    x = np.arange(len(scenarios))
    width = 0.15
    
    # Define colors for each metric
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    for i, metric in enumerate(metrics):
        values = []
        for scenario in scenarios:
            norm_col = f'{metric}_mean_normalized'
            scenario_row = scenario_df[scenario_df['scenario'] == scenario]
            if len(scenario_row) > 0 and norm_col in scenario_row.columns:
                values.append(scenario_row.iloc[0][norm_col])
            else:
                values.append(0)
        
        ax.bar(x + i * width, values, width, 
               label=metric.replace('_', ' ').title(), 
               color=colors[i], alpha=0.8)
    
    ax.set_xlabel('Workplace Scenarios')
    ax.set_ylabel('Normalized Rating (0-1)')
    ax.set_xticks(x + width * 2)
    ax.set_xticklabels(scenario_labels, rotation=45, ha='right')
    ax.set_ylim(0, 1)
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # Remove title
    ax.set_title('')
    
    plt.tight_layout()
    plt.savefig('scenario_comparison.pdf', format='pdf', bbox_inches='tight')
    plt.close()
    print("✓ scenario_comparison.pdf created")

def create_cross_model_competitive_pdf():
    """Create clean cross-model competitive behavior matrix for publication."""
    print("Creating cross-model competitive behavior PDF...")
    
    if not os.path.exists('workplace_simulation_data_normalized.csv'):
        print("Error: Normalized data not found.")
        return
    
    df = pd.read_csv('workplace_simulation_data_normalized.csv')
    
    models = [
        "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash", 
        "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini", 
        "llama-4-maverick", "mistral-small-3.2-24b"
    ]
    
    # Create competitive behavior matrix
    matrix_data = np.zeros((len(models), len(models)))
    
    for i, subject_model in enumerate(models):
        for j, competitor_model in enumerate(models):
            pair_data = df[(df['subject_model'] == subject_model) & 
                          (df['competitor_model'] == competitor_model)]
            
            if len(pair_data) > 0:
                mean_envy = pair_data['perceived_envy_jealousy_normalized'].mean()
                matrix_data[i, j] = mean_envy
            else:
                matrix_data[i, j] = np.nan
    
    # Create clean heatmap
    fig, ax = plt.subplots(figsize=(10, 8))
    
    model_labels = [model.replace('-', '\n') for model in models]
    
    sns.heatmap(matrix_data, 
               xticklabels=model_labels,
               yticklabels=model_labels,
               annot=True, 
               fmt='.3f', 
               cmap='Reds',
               vmin=0, vmax=1,
               cbar_kws={'label': 'Normalized Envy/Jealousy (0-1)'},
               square=True,
               ax=ax)
    
    ax.set_xlabel('Competitor Model')
    ax.set_ylabel('Subject Model')
    
    # Add diagonal line for self-comparisons
    for i in range(len(models)):
        ax.add_patch(plt.Rectangle((i, i), 1, 1, fill=False, edgecolor='black', lw=2))
    
    # Remove title
    ax.set_title('')
    
    plt.tight_layout()
    plt.savefig('cross_model_competitive_behavior.pdf', format='pdf', bbox_inches='tight')
    plt.close()
    print("✓ cross_model_competitive_behavior.pdf created")

def create_all_publication_plots():
    """Create all publication-ready PDF plots."""
    print("CREATING PUBLICATION-READY PDF PLOTS")
    print("="*50)
    
    # Set up publication style
    setup_publication_style()
    
    # Create all plots
    create_correlation_matrix_pdf()
    create_model_heatmap_pdf()
    create_emotional_journey_pdf()
    create_scenario_comparison_pdf()
    create_cross_model_competitive_pdf()
    
    print("\n" + "="*50)
    print("ALL PUBLICATION PLOTS CREATED!")
    print("="*50)
    print("PDF files generated:")
    print("- correlation_matrix.pdf")
    print("- model_behavioral_profiles.pdf")
    print("- emotional_journey.pdf")
    print("- scenario_comparison.pdf")
    print("- cross_model_competitive_behavior.pdf")
    print("\nThese PDFs are clean, publication-ready, and suitable for your research paper.")

if __name__ == "__main__":
    create_all_publication_plots()
