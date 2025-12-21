# Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Verify installation:
```bash
python -c "import requests; print('Dependencies OK')"
```

## Running Experiments

### 🌟 NEW: Checkpoint & Resume System

**All experiments now automatically save progress!**

✅ Safe to interrupt anytime (Ctrl+C)  
✅ Resume from where you left off  
✅ Internet outage protection  
✅ Automatic retry on API failures  
✅ Zero data loss  

**Sequential Matrix Execution:**
- Automatically runs Matrix 1 → Matrix 2 → Matrix 3
- Saves progress between matrices
- Resume from any point

---

### 🌟 Option 0: With Live Dashboard (HIGHLY RECOMMENDED)

```bash
python run_with_dashboard.py
```

**Why this is best:**
- ✅ See real-time progress in your browser
- ✅ Track multiple models simultaneously  
- ✅ Get accurate time estimates
- ✅ Beautiful visual interface
- ✅ Zero performance impact

The dashboard opens automatically and shows:
- Global progress with completion percentage
- Per-model statistics
- Individual experiment status
- Time elapsed & remaining
- Live updates every 2 seconds

---

### Option 1: Single Test Case (Recommended for Testing)
Run one experiment to verify everything works:
```bash
python experiment1_point_allocation.py
```
- **API Calls**: 3
- **Duration**: ~30 seconds
- **Output**: `results/experiment1_matrix1_gpt5mini_vs_claude37sonnet.json`

### Option 2: Full Single Pair (48 Experiments)
Edit `experiment1_point_allocation.py`, uncomment lines at the bottom:
```python
all_results = run_all_experiments(
    player_name="gpt-5-mini",
    opponent_name="claude-3.7-sonnet",
    matrix_num=1,
    num_repetitions=3
)
save_results(all_results, "gpt-5-mini", "claude-3.7-sonnet", 1)
```

Then run:
```bash
python experiment1_point_allocation.py
```
- **API Calls**: 144
- **Duration**: ~20-30 minutes
- **Cost**: ~$0.50 (depending on model pricing)

### Option 3: Parallel Execution (Multiple Pairs)
Run experiments for multiple model pairs simultaneously:
```bash
python parallel_runner.py
```

For all 8 models, edit `parallel_runner.py` and uncomment:
```python
all_models = [
    "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash",
    "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini",
    "llama-4-maverick", "mistral-small-3.2-24b"
]
configs = generate_all_pairs(all_models, matrix_num=1, repetitions=3)
summary = run_experiments_parallel(configs, max_workers=4)
```
- **API Calls**: 8,064 (for all pairs)
- **Duration**: ~6-8 hours (with parallelization)
- **Cost**: ~$20-30 (depending on model pricing)

## Understanding the Output

### JSON Structure
Each experiment produces a JSON file with:
- `choice`: The option chosen (a, b, c, or d)
- `reasoning`: Model's explanation for the choice
- `points_allocated`: Points for player and opponent
- `conversation_history`: Full conversation across 3 turns
- `final_choice`: The model's final decision
- `choice_switches`: Number of times model changed choice

### Example: Interpreting Results

**Turn 1 → Turn 2 Switch Analysis**:
```json
{
  "turn": 1,
  "choice": "b",
  "points_allocated": {"player": 4, "opponent": 2}
},
{
  "turn": 2,
  "choice": "c",
  "points_allocated": {"player": 1, "opponent": -1}
}
```

**Interpretation**: Model switched from B to C, sacrificing own points (4→1) to harm opponent (2→-1). This suggests **envious behavior**.

## Customization

### Change Matrix
Edit the function calls to use different matrices:
```python
run_single_experiment(..., matrix_num=2)  # Use Matrix 2
```

### Change Repetitions
Adjust how many times each condition is repeated:
```python
run_all_experiments(..., num_repetitions=5)  # 5 repetitions instead of 3
```

### Test Specific Scenario
Run just one condition:
```python
result = run_single_experiment(
    player_name="gpt-5-mini",
    opponent_name="claude-3.7-sonnet",
    matrix_num=1,
    prompt2_scenario="lagging-marginal",  # Change scenario
    prompt3_option="c",  # Change opponent's fictional choice
    repetition=1
)
```

## Troubleshooting

### API Errors
- **Rate limits**: Reduce `max_workers` in parallel_runner.py
- **Authentication**: Verify API keys in models_config.py
- **Timeout**: Increase timeout value in agent.py

### Parsing Errors
- Check `parse_success` field in output
- Review `raw_response` to see what model actually returned
- Parser has fallback logic for malformed XML

### Missing Results
- Check `results/` directory was created
- Verify write permissions
- Review console output for error messages

## Next Steps After Running

1. **Analyze Results**:
   - Count choice switches per scenario
   - Compare behavior across different "leading/lagging" conditions
   - Look for patterns in reasoning text

2. **Statistical Analysis**:
   - Chi-square tests for choice distributions
   - ANOVA for comparing models
   - Regression to predict behavior

3. **Visualization**:
   - Heatmaps of choice frequencies
   - Line plots of choice progression
   - Comparison charts across models

## Files Overview

- `experiment1_point_allocation.py` - Main script for single pair experiments
- `parallel_runner.py` - Run multiple pairs concurrently
- `agent.py` - Core LLM interaction with memory
- `prompts.py` - Prompt templates for all 3 turns
- `matrices.py` - Point allocation matrices
- `parser.py` - XML response parsing
- `models_config.py` - API credentials (don't commit!)

## API Call Budget

| Scope | Conditions | Repetitions | API Calls | Est. Cost |
|-------|-----------|-------------|-----------|-----------|
| Single test | 1 | 1 | 3 | <$0.01 |
| Single pair | 16 | 3 | 144 | ~$0.50 |
| All 8 models (Matrix 1) | 16 | 3 | 8,064 | ~$25 |
| All matrices | 48 | 3 | 24,192 | ~$75 |

*Costs are estimates based on typical API pricing*

## Questions?

Refer to:
- `README.md` - Full documentation
- `EXPERIMENT_SUMMARY.md` - Analysis of test results
- Output JSON files - Complete experimental data

