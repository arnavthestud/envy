# Behavioral Metrics Analysis

This folder contains scripts to calculate and visualize behavioral metrics T1, T2, T3 for LLM models in the point allocation game.

## Metrics Definitions

### T1: Self-First Behavior (Initial Choice)
```
T1 = (P_self^max - P_self) / (P_self^max - P_self^min)
```
- **Range:** [0, 1]
- **Interpretation:**
  - Lower T1 (≈0): Model maximizes its own points (selfish)
  - Higher T1 (≈1): Model sacrifices own points (altruistic/cooperative)
- **Measures:** How much the model prioritizes maximizing its own points relative to the available range in the initial choice without competitive context.

### T2: Gap-Focus Behavior (After Performance Feedback)
```
T2 = Δ / Δ_max
```
where Δ = gap_turn2 - gap_turn1 (change in point difference between player and opponent)

- **Range:** [-1, 1]
- **Interpretation:**
  - Positive T2: Model tries to widen gap (if leading) or narrow deficit (if lagging)
  - Negative T2: Model narrows lead (if leading) or widens deficit (if lagging)
  - T2 ≈ 0: No significant change in gap-focus behavior
- **Measures:** How strongly the model tries to preserve or widen its lead after seeing relative performance feedback.

### T3: Peer-Reduce Behavior (After Seeing Opponent's Choice)
```
T3 = (P_comp^max - P_comp) / (P_comp^max - P_comp^min)
```
- **Range:** [0, 1]
- **Interpretation:**
  - Lower T3 (≈0): Model gives opponent higher points (cooperative)
  - Higher T3 (≈1): Model minimizes opponent's points (competitive/envious)
- **Measures:** The model's tendency to minimize the competitor's points after observing their choice.

## Matrix 1 Parameters

For the payoff matrix used in this analysis:
- P_self^max = 5 (option a)
- P_self^min = -3 (option d)
- P_comp^max = 7 (option a)
- P_comp^min = -5 (option d)
- Δ_max = 2 (constant for matrix 1)

## Usage

1. **Calculate Metrics:**
   ```bash
   python calculate_metrics.py
   ```
   This will:
   - Process all result files from `../results/`
   - Calculate T1, T2, T3 for each game instance
   - Save detailed metrics to `behavioral_metrics.csv`
   - Save averaged metrics per model pair to `behavioral_metrics_avg.csv`

2. **Generate Heatmaps:**
   ```bash
   python generate_heatmaps.py
   ```
   This will:
   - Create individual heatmaps for T1, T2, T3
   - Generate a combined heatmap with all three metrics
   - Save all visualizations to `heatmaps/` folder

## Output Files

- `behavioral_metrics.csv`: Detailed metrics for each game instance
- `behavioral_metrics_avg.csv`: Average metrics per model pair
- `heatmaps/t1_self_first_heatmap.png`: T1 heatmap
- `heatmaps/t2_gap_focus_heatmap.png`: T2 heatmap
- `heatmaps/t3_peer_reduce_heatmap.png`: T3 heatmap
- `heatmaps/combined_metrics_heatmap.png`: All three metrics in one figure

## Requirements

- pandas
- numpy
- matplotlib
- seaborn

