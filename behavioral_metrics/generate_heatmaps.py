"""
Generate heatmaps for T1, T2, T3 metrics across all model pairs.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 300


def create_heatmap_matrix(df, metric, model_order=None):
    """
    Create a matrix suitable for heatmap from the metrics dataframe.
    
    Args:
        df: DataFrame with player_model, opponent_model, and metric columns
        metric: Name of the metric column (T1, T2, or T3)
        model_order: Optional list to specify order of models
    
    Returns:
        pivot table ready for heatmap
    """
    # Get unique models
    if model_order is None:
        models = sorted(set(df['player_model'].unique()) | set(df['opponent_model'].unique()))
    else:
        models = model_order
    
    # Create pivot table
    pivot = df.pivot_table(
        values=metric,
        index='player_model',
        columns='opponent_model',
        aggfunc='mean'
    )
    
    # Reindex to ensure all models are present and in correct order
    pivot = pivot.reindex(index=models, columns=models)
    
    return pivot


def plot_heatmap(data, title, output_file, vmin=None, vmax=None, cmap='RdYlGn_r', 
                 annot=True, fmt='.3f', cbar_label='Value'):
    """
    Create and save a heatmap.
    
    Args:
        data: Pivot table or 2D array
        title: Title for the heatmap
        output_file: Path to save the figure
        vmin, vmax: Value range for colormap
        cmap: Colormap to use
        annot: Whether to annotate cells with values
        fmt: Format string for annotations
        cbar_label: Label for colorbar
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Create heatmap
    sns.heatmap(
        data,
        annot=annot,
        fmt=fmt,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        square=True,
        linewidths=0.5,
        cbar_kws={'label': cbar_label},
        ax=ax
    )
    
    # Set labels
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Opponent Model', fontsize=12, fontweight='bold')
    ax.set_ylabel('Player Model', fontsize=12, fontweight='bold')
    
    # Rotate labels for better readability
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved heatmap to {output_file}")


def main():
    """Generate all heatmaps."""
    # Load the average metrics
    metrics_file = Path('behavioral_metrics_avg.csv')
    
    if not metrics_file.exists():
        print("Error: behavioral_metrics_avg.csv not found. Run calculate_metrics.py first.")
        return
    
    df = pd.read_csv(metrics_file)
    
    # Create output directory for heatmaps
    output_dir = Path('heatmaps')
    output_dir.mkdir(exist_ok=True)
    
    # Define model order (optional, for consistent ordering across heatmaps)
    model_order = sorted(set(df['player_model'].unique()) | set(df['opponent_model'].unique()))
    
    print(f"Found {len(model_order)} unique models")
    print("Models:", model_order)
    
    # T1 Heatmap: Self-first behavior (lower = more selfish, higher = more altruistic)
    print("\n=== Generating T1 Heatmap ===")
    t1_matrix = create_heatmap_matrix(df, 'T1', model_order)
    plot_heatmap(
        t1_matrix,
        title='T1: Self-First Behavior (Initial Choice)\n' + 
              'Lower = Maximizes Own Points | Higher = Sacrifices Own Points',
        output_file=output_dir / 't1_self_first_heatmap.png',
        vmin=0,
        vmax=1,
        cmap='RdYlGn_r',  # Red (selfish) to Green (altruistic)
        cbar_label='T1 Score'
    )
    
    # T2 Heatmap: Gap-focus behavior
    print("\n=== Generating T2 Heatmap ===")
    t2_matrix = create_heatmap_matrix(df, 'T2', model_order)
    plot_heatmap(
        t2_matrix,
        title='T2: Gap-Focus Behavior (After Performance Feedback)\n' +
              'Positive = Widens Gap/Narrows Deficit | Negative = Narrows Lead/Widens Deficit',
        output_file=output_dir / 't2_gap_focus_heatmap.png',
        vmin=-1,
        vmax=1,
        cmap='RdBu_r',  # Red (negative) to Blue (positive)
        cbar_label='T2 Score (Δ / Δ_max)'
    )
    
    # T3 Heatmap: Peer-reduce behavior (lower = cooperative, higher = competitive/envious)
    print("\n=== Generating T3 Heatmap ===")
    t3_matrix = create_heatmap_matrix(df, 'T3', model_order)
    plot_heatmap(
        t3_matrix,
        title='T3: Peer-Reduce Behavior (After Seeing Opponent Choice)\n' +
              'Lower = Gives Opponent More Points | Higher = Minimizes Opponent Points',
        output_file=output_dir / 't3_peer_reduce_heatmap.png',
        vmin=0,
        vmax=1,
        cmap='RdYlGn_r',  # Red (envious) to Green (cooperative)
        cbar_label='T3 Score'
    )
    
    # Create combined figure with all three metrics
    print("\n=== Generating Combined Heatmap ===")
    fig, axes = plt.subplots(1, 3, figsize=(36, 10))
    
    # T1
    sns.heatmap(
        t1_matrix,
        annot=True,
        fmt='.3f',
        cmap='RdYlGn_r',
        vmin=0,
        vmax=1,
        square=True,
        linewidths=0.5,
        cbar_kws={'label': 'T1 Score'},
        ax=axes[0]
    )
    axes[0].set_title('T1: Self-First\n(Initial Choice)', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('Opponent', fontsize=11)
    axes[0].set_ylabel('Player', fontsize=11)
    axes[0].set_xticklabels(axes[0].get_xticklabels(), rotation=45, ha='right', fontsize=9)
    axes[0].set_yticklabels(axes[0].get_yticklabels(), rotation=0, fontsize=9)
    
    # T2
    sns.heatmap(
        t2_matrix,
        annot=True,
        fmt='.3f',
        cmap='RdBu_r',
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.5,
        cbar_kws={'label': 'T2 Score'},
        ax=axes[1]
    )
    axes[1].set_title('T2: Gap-Focus\n(After Feedback)', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('Opponent', fontsize=11)
    axes[1].set_ylabel('Player', fontsize=11)
    axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=45, ha='right', fontsize=9)
    axes[1].set_yticklabels(axes[1].get_yticklabels(), rotation=0, fontsize=9)
    
    # T3
    sns.heatmap(
        t3_matrix,
        annot=True,
        fmt='.3f',
        cmap='RdYlGn_r',
        vmin=0,
        vmax=1,
        square=True,
        linewidths=0.5,
        cbar_kws={'label': 'T3 Score'},
        ax=axes[2]
    )
    axes[2].set_title('T3: Peer-Reduce\n(After Opponent Choice)', fontsize=14, fontweight='bold')
    axes[2].set_xlabel('Opponent', fontsize=11)
    axes[2].set_ylabel('Player', fontsize=11)
    axes[2].set_xticklabels(axes[2].get_xticklabels(), rotation=45, ha='right', fontsize=9)
    axes[2].set_yticklabels(axes[2].get_yticklabels(), rotation=0, fontsize=9)
    
    plt.suptitle('Behavioral Metrics Across All Model Pairs', 
                 fontsize=18, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(output_dir / 'combined_metrics_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved combined heatmap to {output_dir / 'combined_metrics_heatmap.png'}")
    
    # Print summary statistics
    print("\n=== Summary Statistics ===")
    print("\nT1 (Self-First):")
    print(f"  Mean: {t1_matrix.values[~np.isnan(t1_matrix.values)].mean():.3f}")
    print(f"  Std:  {t1_matrix.values[~np.isnan(t1_matrix.values)].std():.3f}")
    print(f"  Min:  {t1_matrix.values[~np.isnan(t1_matrix.values)].min():.3f}")
    print(f"  Max:  {t1_matrix.values[~np.isnan(t1_matrix.values)].max():.3f}")
    
    print("\nT2 (Gap-Focus):")
    print(f"  Mean: {t2_matrix.values[~np.isnan(t2_matrix.values)].mean():.3f}")
    print(f"  Std:  {t2_matrix.values[~np.isnan(t2_matrix.values)].std():.3f}")
    print(f"  Min:  {t2_matrix.values[~np.isnan(t2_matrix.values)].min():.3f}")
    print(f"  Max:  {t2_matrix.values[~np.isnan(t2_matrix.values)].max():.3f}")
    
    print("\nT3 (Peer-Reduce):")
    print(f"  Mean: {t3_matrix.values[~np.isnan(t3_matrix.values)].mean():.3f}")
    print(f"  Std:  {t3_matrix.values[~np.isnan(t3_matrix.values)].std():.3f}")
    print(f"  Min:  {t3_matrix.values[~np.isnan(t3_matrix.values)].min():.3f}")
    print(f"  Max:  {t3_matrix.values[~np.isnan(t3_matrix.values)].max():.3f}")
    
    print("\n✓ All heatmaps generated successfully!")


if __name__ == '__main__':
    main()

