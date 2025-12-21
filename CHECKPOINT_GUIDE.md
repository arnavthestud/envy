# Checkpoint & Resume System Guide

## Overview

The checkpoint system ensures **zero data loss** from internet interruptions, API failures, or manual stops. Every completed experiment is saved immediately, allowing resumption from exactly where you left off.

## Key Features

✅ **Automatic Checkpointing** - Saves after every completed experiment  
✅ **Automatic Retry** - 3 attempts with exponential backoff for failed API calls  
✅ **Resume from Interruption** - Continue exactly where you stopped  
✅ **Sequential Matrix Execution** - Runs Matrix 1 → 2 → 3 automatically  
✅ **Human-Readable** - JSON checkpoint files you can inspect  
✅ **No Re-running** - Skips already completed experiments  

## How It Works

### Checkpoint Process

```
1. Experiment starts
   ↓
2. Makes 3 API calls (Turns 1, 2, 3)
   ↓ [If API fails]
3. Automatic retry with exponential backoff (3 attempts)
   ↓ [If all retries fail]
4. Skip experiment, mark for retry on resume
   ↓ [If successful]
5. Save result to checkpoint file IMMEDIATELY
   ↓
6. Continue to next experiment
```

### Checkpoint Files

Located in `checkpoints/` directory:

1. **Per-pair checkpoints**: `checkpoint_{player}_vs_{opponent}_m{matrix}.json`
   - Tracks completed experiments for each model pair
   - Contains full results for recovery
   - Updated after each experiment completes

2. **Global progress**: `global_progress.json`
   - Tracks current matrix and completed matrices
   - Used for sequential matrix runs
   - Allows resuming across matrices

## Usage

### Running with Checkpoints (Automatic)

**All experiments automatically use checkpoints!**

```bash
python run_with_dashboard.py
```

Select option 3, 4, or 5 for sequential matrix runs (Matrix 1 → 2 → 3).

### What Happens on Interruption

**Scenario 1: Internet goes down during experiment**
```
✅ Completed experiments: Saved in checkpoint
⏳ Current experiment: Will retry with exponential backoff
❌ Remaining experiments: Will run when you resume
```

**Scenario 2: You press Ctrl+C**
```
💾 All completed experiments saved
🔄 Can resume anytime - just run the same command again
```

**Scenario 3: Power outage / computer crash**
```
💾 Checkpoint files persist on disk
🔄 Resume by running the same command
✅ Zero data loss (except current experiment)
```

### Resuming

**Just run the same command again:**

```bash
python run_with_dashboard.py
```

Or for sequential runs:

```bash
python sequential_runner.py
```

The system will:
1. Detect existing checkpoints
2. Load completed experiments
3. Skip them automatically
4. Continue from next incomplete experiment

### Example Output

```
📂 Checkpoint loaded: checkpoints/checkpoint_gpt5mini_vs_claude37sonnet_m1.json
   Found 23 completed experiments

✓ Skipping completed: leading-significant, choice=a, rep=1
✓ Skipping completed: leading-significant, choice=a, rep=2
✓ Skipping completed: leading-significant, choice=a, rep=3
...

Progress: 24/48 (23 from checkpoint)

Running experiment: gpt-5-mini vs claude-3.7-sonnet
Matrix: 1, Scenario: leading-significant, Opponent choice: b, Rep: 1
```

## Sequential Matrix Execution

**Runs Matrix 1 → Matrix 2 → Matrix 3 automatically!**

### How It Works

```
Start
  ↓
Run all experiments for Matrix 1
  ↓
💾 Save progress: "Matrix 1 complete"
  ↓
⏸️ 10 second break
  ↓
Run all experiments for Matrix 2
  ↓
💾 Save progress: "Matrix 2 complete"
  ↓
⏸️ 10 second break
  ↓
Run all experiments for Matrix 3
  ↓
💾 Save progress: "Matrix 3 complete"
  ↓
🎉 All done!
```

### Interruption Handling

**If interrupted during Matrix 2:**

```bash
python sequential_runner.py
```

Output:
```
📂 Found previous run:
   Last matrix: 2
   Completed matrices: [1]

   Resume from last matrix? (yes/no) [yes]: yes
   ✅ Resuming from Matrix 2
```

The system will:
- Skip Matrix 1 entirely (already complete)
- Resume Matrix 2 from where it stopped
- Continue to Matrix 3 when Matrix 2 finishes

## Retry Logic

**Every API call has 3 attempts with exponential backoff:**

```
Attempt 1: Immediate
   ↓ [Fails]
Wait 2 seconds
   ↓
Attempt 2: After 2s
   ↓ [Fails]
Wait 4 seconds
   ↓
Attempt 3: After 4s (total 6s waited)
   ↓ [Fails]
Skip experiment (can retry on resume)
```

This handles:
- Temporary network glitches
- Rate limit errors
- API server issues
- Random timeouts

## Manual Checkpoint Management

### View Checkpoint Contents

```python
import json

with open('checkpoints/checkpoint_gpt5mini_vs_claude37sonnet_m1.json', 'r') as f:
    checkpoint = json.load(f)

print(f"Completed: {checkpoint['completed_count']}")
print(f"Last updated: {checkpoint['last_updated']}")
```

### Clear Checkpoints (Start Fresh)

```bash
# Clear all checkpoints
rm -rf checkpoints/

# Clear specific checkpoint
rm checkpoints/checkpoint_gpt5mini_vs_claude37sonnet_m1.json
```

### Force Re-run Specific Experiment

Edit checkpoint JSON file and remove the experiment entry, or just delete the checkpoint file.

## Checkpoint File Structure

### Per-Pair Checkpoint

```json
{
  "player": "gpt-5-mini",
  "opponent": "claude-3.7-sonnet",
  "matrix": 1,
  "last_updated": "2025-11-20T16:45:23.123456",
  "completed_count": 23,
  "completed_experiments": {
    "abc123hash": {
      "scenario": "leading-significant",
      "opponent_choice": "a",
      "repetition": 1,
      "final_choice": "b",
      "timestamp": "2025-11-20T16:34:51.668389",
      "full_result": { /* Complete experiment result */ }
    }
  }
}
```

### Global Progress

```json
{
  "current_matrix": 2,
  "completed_matrices": [1],
  "total_matrices": 3,
  "last_updated": "2025-11-20T18:00:00.000000",
  "all_configs": {
    "models": ["gpt-5-mini", "claude-3.7-sonnet"],
    "repetitions": 3
  }
}
```

## Best Practices

### For Long Runs (8+ hours)

1. **Use sequential runner** for all 3 matrices
   ```bash
   python run_with_dashboard.py
   # Choose option 3, 4, or 5
   ```

2. **Monitor dashboard** to track progress

3. **Don't worry about interruptions** - checkpoints handle it

4. **Check checkpoints directory** periodically to verify saving

### For Testing

1. **Run test mode first** (option 1)
2. **Verify checkpoint creation** in `checkpoints/`
3. **Test interruption**:
   - Start experiment
   - Press Ctrl+C after a few experiments
   - Run again - should resume!

### For Maximum Reliability

1. **Stable internet** preferred but not required
2. **Keep laptop plugged in** for long runs
3. **Close unnecessary apps** to prevent system issues
4. **Monitor disk space** for results and checkpoints

## Troubleshooting

### Checkpoint Not Loading

**Symptom**: Re-running experiments that should be skipped

**Solution**:
```bash
# Check if checkpoint exists
ls checkpoints/

# Verify checkpoint format
python -m json.tool checkpoints/checkpoint_*.json

# If corrupted, delete and restart
rm checkpoints/checkpoint_*.json
```

### Resume Not Working

**Symptom**: "Found previous run" not showing

**Solution**:
- Check `checkpoints/global_progress.json` exists
- Verify you're using the same models
- Use correct runner script (`sequential_runner.py` for matrix runs)

### Experiments Failing Repeatedly

**Symptom**: All 3 retry attempts fail consistently

**Possible causes**:
1. **API key invalid** - Check `models_config.py`
2. **Network down** - Check internet connection
3. **Model unavailable** - Try different model
4. **Rate limits** - Reduce `max_workers`

**Solution**:
```bash
# Test single model
python experiment1_point_allocation.py

# Check API keys
python -c "from models_config import MODELS; print(MODELS['gpt-5-mini'])"
```

## Advanced: Programmatic Access

### Check Experiment Status

```python
from checkpoint_manager import get_checkpoint_manager

cm = get_checkpoint_manager()
checkpoint = cm.load_checkpoint("gpt-5-mini", "claude-3.7-sonnet", 1)

if cm.is_experiment_completed(checkpoint, "gpt-5-mini", "claude-3.7-sonnet", 
                               1, "leading-significant", "a", 1):
    print("Already completed!")
```

### Get Completed Result

```python
result = cm.get_completed_experiment(
    checkpoint, "gpt-5-mini", "claude-3.7-sonnet",
    1, "leading-significant", "a", 1
)
print(f"Final choice: {result['final_choice']}")
```

## Summary

**Benefits:**
- ✅ Internet interruption = No problem
- ✅ Power outage = Resume from checkpoint
- ✅ Manual stop = Continue later
- ✅ API failures = Automatic retry
- ✅ Sequential matrices = Fully automated

**Zero Risk:**
- No lost data
- No re-running completed work
- No manual intervention needed

**Just run and forget!**

```bash
python run_with_dashboard.py
```

The system handles everything else. 🎉

