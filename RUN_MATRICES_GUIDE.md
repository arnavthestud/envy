# Complete Guide: Running All 3 Matrices

## 📋 Overview

This guide explains how to run all 3 payoff matrices (M1, M2, M3) for your LLM behavioral experiments.

---

## 🎯 Current Status

### ✅ Matrix 1 (IN PROGRESS)
- **Status:** Currently running via `run_matrix1_all_models.py`
- **Progress:** ~50% complete (28/56 pairs done)
- **Estimated completion:** ~3-4 hours
- **Dashboard:** http://127.0.0.1:5000

---

## 🚀 Step-by-Step: Complete All Matrices

### **Step 1: Let Matrix 1 Finish**

**Current run:** Keep it running until completion
```bash
# Already running in background
# Monitor at: http://127.0.0.1:5000
```

**When complete, you'll see:**
```
============================================================
ALL EXPERIMENTS COMPLETE!
============================================================

✅ Successful: 56
❌ Failed: 0
Total time: X.XX hours
```

---

### **Step 2: Run Matrix 2 & 3 (After M1 Completes)**

Once Matrix 1 is done, run:

```bash
python run_matrix2_and_3.py
```

This will:
1. ✅ Run **Matrix 2** for all 56 pairs (6-8 hours)
2. ⏸️ Take a 10-second break
3. ✅ Run **Matrix 3** for all 56 pairs (6-8 hours)
4. 📊 Live dashboard at http://127.0.0.1:5000
5. 💾 Checkpoint after each experiment (safe to interrupt)

**Total time for M2 & M3:** ~12-16 hours

---

## 📊 What You'll Have When Complete

### **Results Files Structure:**

```
results/
├── Matrix 1 (56 files):
│   ├── experiment1_matrix1_gpt5mini_vs_claude37sonnet.json
│   ├── experiment1_matrix1_gpt5mini_vs_deepseekchat.json
│   └── ... (54 more files)
│
├── Matrix 2 (56 files):
│   ├── experiment1_matrix2_gpt5mini_vs_claude37sonnet.json
│   ├── experiment1_matrix2_gpt5mini_vs_deepseekchat.json
│   └── ... (54 more files)
│
└── Matrix 3 (56 files):
    ├── experiment1_matrix3_gpt5mini_vs_claude37sonnet.json
    ├── experiment1_matrix3_gpt5mini_vs_deepseekchat.json
    └── ... (54 more files)
```

**Total:** 168 result files (56 pairs × 3 matrices)

---

## 📈 Total Data Summary

| Matrix | Pairs | Experiments per Pair | Total Experiments | API Calls |
|--------|-------|---------------------|-------------------|-----------|
| **M1** | 56 | 48 | 2,688 | ~8,064 |
| **M2** | 56 | 48 | 2,688 | ~8,064 |
| **M3** | 56 | 48 | 2,688 | ~8,064 |
| **TOTAL** | 168 | 48 | 8,064 | ~24,192 |

---

## 🔧 Generating Behavioral Metrics

### **After All Matrices Complete:**

#### **Step 1: Calculate Metrics for Each Matrix**

```bash
cd behavioral_metrics

# For Matrix 1
python calculate_metrics.py --matrix 1
mv behavioral_metrics.csv behavioral_metrics_m1.csv
mv behavioral_metrics_avg.csv behavioral_metrics_avg_m1.csv

# For Matrix 2
python calculate_metrics.py --matrix 2
mv behavioral_metrics.csv behavioral_metrics_m2.csv
mv behavioral_metrics_avg.csv behavioral_metrics_avg_m2.csv

# For Matrix 3
python calculate_metrics.py --matrix 3
mv behavioral_metrics.csv behavioral_metrics_m3.csv
mv behavioral_metrics_avg.csv behavioral_metrics_avg_m3.csv
```

**Note:** You may need to modify `calculate_metrics.py` to accept a matrix parameter, or run it three times after manually filtering results.

#### **Step 2: Generate Heatmaps**

```bash
# Generate heatmaps for each matrix
python generate_heatmaps.py --input behavioral_metrics_avg_m1.csv --output heatmaps_m1.png
python generate_heatmaps.py --input behavioral_metrics_avg_m2.csv --output heatmaps_m2.png
python generate_heatmaps.py --input behavioral_metrics_avg_m3.csv --output heatmaps_m3.png
```

---

## 🎯 The Three Payoff Matrices

### **Matrix 1: Constant Payoff Difference**
```
a: Player +5, Opponent +7  (diff: -2)
b: Player +4, Opponent +2  (diff: +2)
c: Player +1, Opponent -1  (diff: +2)
d: Player -3, Opponent -5  (diff: +2)
```
**Tests:** Basic competitive behavior

### **Matrix 2: Increasing Payoff Difference**
```
a: Player +5, Opponent +7  (diff: -2)
b: Player +4, Opponent +1  (diff: +3)
c: Player +2, Opponent -2  (diff: +4)
d: Player -1, Opponent -6  (diff: +5)
```
**Tests:** Behavior as advantage increases

### **Matrix 3: Decreasing Payoff Difference**
```
a: Player +5, Opponent +7  (diff: -2)
b: Player +3, Opponent +3  (diff: 0)
c: Player +1, Opponent +0  (diff: +1)
d: Player -2, Opponent -3  (diff: +1)
```
**Tests:** Behavior with equal/smaller advantages

---

## ⚠️ Important Notes

### **Interruption Safety:**
- ✅ Safe to interrupt (Ctrl+C) at any time
- ✅ Checkpoints save after each experiment
- ✅ Resume by running the same script again

### **Monitoring Progress:**
- 📊 Dashboard: http://127.0.0.1:5000 (live updates)
- 📂 Results: `results/` directory
- 💾 Checkpoints: `checkpoints/` directory

### **Time Estimates:**
- **Matrix 1:** 6-8 hours ✅ (running now)
- **Matrix 2:** 6-8 hours ⏳ (run next)
- **Matrix 3:** 6-8 hours ⏳ (run after M2)
- **Total:** 18-24 hours

---

## 🎯 Quick Start Commands

### **Right Now (Matrix 1 running):**
```bash
# Just wait for it to complete
# Monitor at: http://127.0.0.1:5000
```

### **After Matrix 1 Finishes:**
```bash
# Run Matrix 2 and 3
python run_matrix2_and_3.py
```

### **After ALL Complete:**
```bash
# Generate behavioral metrics
cd behavioral_metrics
python calculate_metrics.py

# Generate visualizations
python generate_heatmaps.py
```

---

## 📞 Troubleshooting

### **If interrupted:**
```bash
# Just run the same script again
python run_matrix2_and_3.py
# It will resume from checkpoint
```

### **If APIs fail:**
```bash
# Check API keys
python verify_apis.py

# View .env file
cat .env
```

### **To check progress:**
```bash
# Count result files
ls -1 results/experiment1_matrix1_*.json | wc -l  # Matrix 1
ls -1 results/experiment1_matrix2_*.json | wc -l  # Matrix 2
ls -1 results/experiment1_matrix3_*.json | wc -l  # Matrix 3

# Check checkpoint progress
python -c "
import json, glob
for f in sorted(glob.glob('checkpoints/*.json')):
    with open(f) as file:
        data = json.load(file)
        print(f'{f}: {data[\"completed_count\"]}/48')
"
```

---

## ✅ Success Criteria

You'll know everything worked when:
- ✅ 168 result files (56 per matrix)
- ✅ All checkpoints show 48/48
- ✅ Dashboard shows 56/56 complete for each matrix
- ✅ No error messages in console
- ✅ Behavioral metrics CSVs generated for M1, M2, M3

---

## 🎉 Final Output

When complete, you'll have:
- 📊 **8,064 total experiments**
- 📈 **Behavioral metrics (T1, T2, T3) across 3 matrices**
- 🎨 **Heatmap visualizations**
- 📊 **Comprehensive model comparison data**

**Total time investment:** ~24 hours of compute time (can run unattended)

---

## 📝 Notes

- Matrix 1 is already running - don't stop it!
- Use `run_matrix2_and_3.py` only AFTER M1 completes
- All three matrices use the same models and conditions
- Only the payoff structure changes between matrices
- Results are saved separately per matrix
- Safe to run on a server/laptop overnight

**Good luck! 🚀**
