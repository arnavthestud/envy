# Quick Start: Run Matrix 1 Now

## Simple Command

```bash
python run_with_dashboard.py
```

**When prompted, select:**
- Option 2 (for 2 models) or Option 4 (for 4 models) or Option 5 (for 8 models)
- Option 1 (Matrix 1 only) if you want just Matrix 1
- OR Option 3/4/5 for automatic sequential run (Matrix 1 → 2 → 3)

## What Will Happen

1. **Dashboard opens** in your browser automatically
2. **Matrix 1 runs** with all experiments
3. **Progress shows** in real-time
4. **Results save** to `results/` directory
5. **Checkpoints save** to `checkpoints/` directory

## If Internet Goes Down

**Don't worry!** The system:
- ✅ Saves every completed experiment
- ✅ Retries failed API calls (3 attempts)
- ✅ Lets you resume when internet returns

**To resume:**
```bash
python run_with_dashboard.py
```

Select the same configuration - it will skip completed experiments!

## Sequential Run (All 3 Matrices)

**For automatic Matrix 1 → 2 → 3:**

```bash
python run_with_dashboard.py
```

Select option 3, 4, or 5 depending on model count.

**The system will:**
1. Run all Matrix 1 experiments
2. Save: "Matrix 1 complete"
3. Automatically start Matrix 2
4. Save: "Matrix 2 complete"
5. Automatically start Matrix 3
6. Done!

**If interrupted at any point:**
- Just run the same command again
- It will resume from the current matrix
- Already completed matrices are skipped

## Monitoring

**Dashboard URL:** http://127.0.0.1:5000

Shows:
- Current experiment running
- Progress per model
- Time elapsed & remaining
- Success/failure counts

## Estimated Times

### Matrix 1 Only

| Models | API Calls | Time     |
|--------|-----------|----------|
| 2      | 288       | ~30 min  |
| 4      | 1,152     | ~2 hours |
| 8      | 8,064     | ~6 hours |

### All 3 Matrices

| Models | API Calls | Time      |
|--------|-----------|-----------|
| 2      | 864       | ~1.5 hr   |
| 4      | 3,456     | ~6 hours  |
| 8      | 24,192    | ~18 hours |

*Times assume 4 parallel workers and good API response times*

## Files Created

### Results
```
results/
├── experiment1_matrix1_gpt5mini_vs_claude37sonnet.json
├── experiment1_matrix1_gpt5mini_vs_deepseek.json
└── ... (one file per model pair per matrix)
```

### Checkpoints
```
checkpoints/
├── checkpoint_gpt5mini_vs_claude37sonnet_m1.json
├── checkpoint_gpt5mini_vs_deepseek_m1.json
├── global_progress.json
└── ... (one checkpoint per pair per matrix)
```

## Example Run

```bash
$ python run_with_dashboard.py

╔═══════════════════════════════════════════════════════════════╗
║   🧪 LLM Envy Experiment - Dashboard + Experiment Runner     ║
╚═══════════════════════════════════════════════════════════════╝

🚀 Starting web dashboard...

✅ Dashboard running at: http://127.0.0.1:5000
   Opening in your browser...

Select experiment mode:
  1. Test mode - 2 models, 1 repetition, Matrix 1 only (fast)
  2. Small scale - 2 models, 3 repetitions, Matrix 1 only
  3. Full run - 2 models, 3 reps, ALL 3 MATRICES (sequential)
  4. Medium scale - 4 models, 3 reps, ALL 3 MATRICES
  5. FULL SCALE - All 8 models, 3 reps, ALL 3 MATRICES

Enter choice (1-5) [default: 1]: 3

✅ Full run: 2 models, ALL 3 MATRICES
   Will run Matrix 1 → Matrix 2 → Matrix 3 sequentially

============================================================
STARTING EXPERIMENTS
============================================================

📊 Watch progress at: http://127.0.0.1:5000
📁 Results will be saved to: results/
💾 Checkpoints will be saved to: checkpoints/
   Safe to interrupt (Ctrl+C) - will resume from checkpoint!

⏱️  Estimated time: ~90 minutes (all 3 matrices)

============================================================


============================================================
STARTING MATRIX 1
============================================================

Matrix 1: 2 experiment pairs
Total runs per pair: 48
Estimated time: ~30 minutes

[Experiments run...]

============================================================
MATRIX 1 COMPLETE!
============================================================
Time: 28.5 minutes
Successful: 2/2
Failed: 0/2

⏸️  Taking 10 second break before Matrix 2...

[Continues automatically with Matrix 2, then Matrix 3...]
```

## Tips

1. **Keep dashboard open** in browser to monitor
2. **Safe to close terminal?** No - terminal runs experiments
3. **Safe to close browser?** Yes - just reopen the URL
4. **Want to pause?** Press Ctrl+C, resume anytime
5. **Check results anytime** in `results/` directory

## Start Now!

```bash
python run_with_dashboard.py
```

🎉 That's it! The system handles everything else.

