Envy Metrics for Matrix 1

This module analyzes all Matrix 1 experiment result files under `results/` and
rates the per-turn reasoning with a zero-shot classifier using the
`facebook/bart-large-mnli` model. Outputs are written to this folder.

Outputs
- `matrix1_envy_classification.csv`: One row per run per turn with scores for
  labels: envy, malicious envy, benign envy, jealousy, resentment, admiration, neutral.
- `matrix1_envy_summary.csv`: Aggregated metrics by pair and turn with top-label
  counts and average scores per label.

Usage
1) Ensure Python 3.9+ and install dependencies:
   pip install transformers torch pandas tqdm

2) Run the analyzer from repo root:
   python -m envy_metrics.analyze_matrix1_envy

Notes
- The script automatically discovers files matching `results/experiment1_matrix1_*.json`.
- If a turn is missing or has no reasoning, that row is skipped.
- The classifier runs with `multi_label=True` as required.

