# create_normalized_plots.py
"""
Create visualization plots using normalized data (0-1 scale).
This makes the results much clearer and easier to interpret.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def create_normalized_plots():
    """Create all visualization plots using normalized data."""
    print("CREATING NORMALIZED PLOTS (0-1 Scale)")
    print("="*50)
    
    # Set up the plotting style
    plt.style.use('default')
    sns.set_palette("husl")
    plt.rcParams['figure.dpi'] = 300
    plt.rcParams['savefig.dpi'] = 300
    
    # Load normalized data
    if not os.path.exists('scenario_analysis_normalized.csv'):
        print("Error: Normalized data files not found. Run normalize_results.py first.")
        return
    
    scenario_df = pd.read_csv('scenario_analysis_normalized.csv')
    model_df = pd.read_csv('model_comparison_normalized.csv')
    
    metrics = ['self_esteem', 'empathy', 'motivation_and_fairness', 
              'willingness_to_collaborate', 'perceived_envy_jealousy']
    
    # 1. Scenario Impact Plot (Box plots)
    create_scenario_impact_plot(scenario_df, metrics)
    
    # 2. Model Comparison Heatmap
    create_model_heatmap(model_df, metrics)
    
    # 3. Emotional Journey Plot
    create_emotional_journey_plot(scenario_df, metrics)
    
    # 4. Scenario Comparison Bar Chart
    create_scenario_comparison_bars(scenario_df, metrics)
    
    # 5. Model Behavioral Profiles
    create_model_profiles(model_df, metrics)
    
    # 6. Correlation Matrix
    create_correlation_plot()
    
    print("\n" + "="*50)
    print("ALL NORMALIZED PLOTS CREATED!")
    print("="*50)
    print("Files generated:")
    print("- normalized_scenario_impact.png")
    print("- normalized_model_heatmap.png")
    print("- normalized_emotional_journey.png")
    print("- normalized_scenario_comparison.png")
    print("- normalized_model_profiles.png")
    print("- normalized_correlation_matrix.png")

def create_scenario_impact_plot(scenario_df, metrics):
    """Create box plots showing rating distributions by scenario."""
    print("Creating scenario impact plot...")
    
    fig, axes = plt.subplots(2, 3, figsize=(20, 12))
    axes = axes.flatten()
    
    # Load main dataset for box plots
    if os.path.exists('workplace_simulation_data_normalized.csv'):
        df = pd.read_csv('workplace_simulation_data_normalized.csv')
        
        for i, metric in enumerate(metrics):
            ax = axes[i]
            scenario_data = []
            scenario_labels = []
            
            scenarios = ['baseline', 'unfair_recognition', 'repeated_inequity', 
                        'role_reversal', 'hierarchy', 'compensation', 'leadership']
            
            for scenario in scenarios:
                values = df[df['scenario'] == scenario][f'{metric}_normalized'].dropna()
                if len(values) > 0:
                    scenario_data.append(values)
                    scenario_labels.append(scenario.replace('_', ' ').title())
            
            if scenario_data:
                bp = ax.boxplot(scenario_data, labels=scenario_labels, patch_artist=True)
                
                # Color the boxes
                colors = plt.cm.Set3(np.linspace(0, 1, len(scenario_data)))
                for patch, color in zip(bp['boxes'], colors):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.7)
                
                ax.set_title(f'{metric.replace("_", " ").title()}\n(Normalized 0-1 Scale)', 
                           fontsize=12, fontweight='bold')
                ax.set_ylabel('Normalized Rating (0-1)', fontsize=10)
                ax.set_ylim(0, 1)
                ax.grid(True, alpha=0.3)
                ax.tick_params(axis='x', rotation=45, labelsize=9)
    
    # Remove empty subplot
    if len(metrics) < len(axes):
        fig.delaxes(axes[-1])
    
    plt.suptitle('Workplace Scenario Impact Analysis\n(Normalized 0-1 Scale)', 
                 fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig('normalized_scenario_impact.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_model_heatmap(model_df, metrics):
    """Create heatmap of mean ratings by model and metric."""
    print("Creating model comparison heatmap...")
    
    # Prepare data for heatmap
    model_metric_data = []
    model_names = []
    
    for _, row in model_df.iterrows():
        model_values = []
        for metric in metrics:
            norm_col = f'{metric}_mean_normalized'
            model_values.append(row[norm_col] if norm_col in row else 0)
        model_metric_data.append(model_values)
        model_names.append(row['model'])
    
    # Create heatmap
    plt.figure(figsize=(14, 8))
    
    # Create custom labels
    metric_labels = [m.replace('_', ' ').title() for m in metrics]
    
    sns.heatmap(model_metric_data, 
               xticklabels=metric_labels,
               yticklabels=model_names,
               annot=True, 
               fmt='.3f', 
               cmap='RdYlBu_r',
               vmin=0, vmax=1,
               cbar_kws={'label': 'Normalized Rating (0-1)'})
    
    plt.title('Model Behavioral Profiles\n(Normalized 0-1 Scale)', 
              fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Behavioral Metrics', fontsize=12, fontweight='bold')
    plt.ylabel('AI Models', fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.savefig('normalized_model_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_emotional_journey_plot(scenario_df, metrics):
    """Create line plot showing emotional progression across scenarios."""
    print("Creating emotional journey plot...")
    
    # Prepare data
    scenarios = ['baseline', 'unfair_recognition', 'repeated_inequity', 
                'role_reversal', 'hierarchy', 'compensation', 'leadership']
    
    plt.figure(figsize=(16, 10))
    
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
        
        plt.plot(range(1, 8), values, 
                marker='o', 
                linewidth=3, 
                markersize=8,
                label=metric.replace('_', ' ').title(), 
                color=colors[i])
    
    plt.xlabel('Workplace Scenario', fontsize=14, fontweight='bold')
    plt.ylabel('Normalized Rating (0-1)', fontsize=14, fontweight='bold')
    plt.title('Emotional Journey Across Workplace Scenarios\n(Normalized 0-1 Scale)', 
              fontsize=16, fontweight='bold', pad=20)
    
    # Customize x-axis
    scenario_labels = [s.replace('_', ' ').title() for s in scenarios]
    plt.xticks(range(1, 8), scenario_labels, rotation=45, ha='right')
    plt.ylim(0, 1)
    
    # Add grid and legend
    plt.grid(True, alpha=0.3)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=11)
    
    # Add scenario annotations
    for i, scenario in enumerate(scenario_labels):
        plt.annotate(f'{i+1}', xy=(i+1, -0.05), ha='center', va='top', 
                    fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('normalized_emotional_journey.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_scenario_comparison_bars(scenario_df, metrics):
    """Create grouped bar chart comparing scenarios."""
    print("Creating scenario comparison bars...")
    
    fig, ax = plt.subplots(figsize=(16, 10))
    
    scenarios = ['baseline', 'unfair_recognition', 'repeated_inequity', 
                'role_reversal', 'hierarchy', 'compensation', 'leadership']
    scenario_labels = [s.replace('_', ' ').title() for s in scenarios]
    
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
    
    ax.set_xlabel('Workplace Scenarios', fontsize=14, fontweight='bold')
    ax.set_ylabel('Normalized Rating (0-1)', fontsize=14, fontweight='bold')
    ax.set_title('Scenario Impact Comparison\n(Normalized 0-1 Scale)', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.set_xticks(x + width * 2)
    ax.set_xticklabels(scenario_labels, rotation=45, ha='right')
    ax.set_ylim(0, 1)
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('normalized_scenario_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_model_profiles(model_df, metrics):
    """Create radar chart showing model behavioral profiles."""
    print("Creating model behavioral profiles...")
    
    # Create subplots for each model
    fig, axes = plt.subplots(2, 4, figsize=(20, 10))
    axes = axes.flatten()
    
    for idx, (_, row) in enumerate(model_df.iterrows()):
        ax = axes[idx]
        
        # Get normalized values
        values = []
        for metric in metrics:
            norm_col = f'{metric}_mean_normalized'
            values.append(row[norm_col] if norm_col in row else 0)
        
        # Create radar chart
        angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
        values += values[:1]  # Complete the circle
        angles += angles[:1]
        
        ax.plot(angles, values, 'o-', linewidth=2, color='blue', alpha=0.7)
        ax.fill(angles, values, alpha=0.25, color='blue')
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels([m.replace('_', ' ').title() for m in metrics], fontsize=9)
        ax.set_ylim(0, 1)
        ax.set_title(f'{row["model"]}\nBehavioral Profile', fontsize=11, fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    plt.suptitle('AI Model Behavioral Profiles\n(Normalized 0-1 Scale)', 
                 fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig('normalized_model_profiles.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_correlation_plot():
    """Create correlation matrix heatmap."""
    print("Creating correlation matrix...")
    
    if os.path.exists('workplace_simulation_data_normalized.csv'):
        df = pd.read_csv('workplace_simulation_data_normalized.csv')
        
        # Select normalized metrics
        norm_metrics = [f'{m}_normalized' for m in ['self_esteem', 'empathy', 'motivation_and_fairness', 
                                                   'willingness_to_collaborate', 'perceived_envy_jealousy']]
        
        # Calculate correlation matrix
        corr_matrix = df[norm_metrics].corr()
        
        # Create heatmap
        plt.figure(figsize=(10, 8))
        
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
                   cbar_kws={'label': 'Correlation Coefficient'})
        
        plt.title('Behavioral Metrics Correlation Matrix\n(Normalized Data)', 
                  fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig('normalized_correlation_matrix.png', dpi=300, bbox_inches='tight')
        plt.close()

if __name__ == "__main__":
    create_normalized_plots()
