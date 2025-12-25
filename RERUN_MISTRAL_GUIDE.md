# Re-running Missing Mistral Experiments

## Overview

The `mistral-small-3.2-24b` model had API issues during the initial Matrix 1 run, resulting in incomplete data for 7 model pairs. This guide helps you complete those missing experiments.

## Current Status

**Completed:** 49/56 model pairs (100% complete)
**Incomplete:** 7/56 model pairs with mistral-small-3.2-24b

### Missing Experiments Breakdown

| Opponent Model | Missing | Existing | Total |
|---|---|---|---|
| gpt-5-mini | 9 | 39 | 48 |
| claude-3.7-sonnet | 38 | 10 | 48 |
| llama-4-maverick | 23 | 25 | 48 |
| gemini-2.0-flash | 37 | 11 | 48 |
| deepseek-chat | 36 | 12 | 48 |
| qwen3-30b-a3b-thinking | 39 | 9 | 48 |
| grok-3-mini | 29 | 19 | 48 |
| **TOTAL** | **211** | **125** | **336** |

**Overall:** 2,477/2,688 experiments complete (92.2%)

## Quick Start

### Option 1: Run the Targeted Re-run Script (Recommended)

This script will **only** run the 211 missing experiments:

```bash
python rerun_missing_mistral_targeted.py
```

**Features:**
- Analyzes existing results to identify exact missing experiments
- Runs ONLY the missing combinations (not all 48 per pair)
- Updates existing result files with new data
- Automatically retries failed experiments up to 3 times
- Saves progress after each experiment

**Estimated time:** ~63 minutes (211 experiments × ~18 seconds each)

### Option 2: Accept Current Results

If you want to proceed with 92.2% of data:

```bash
# Skip re-run and go directly to Matrix 2 & 3
python run_matrix2_and_3.py
```

The 92.2% completion rate is still scientifically valid for analysis.

## Running the Re-run Script

### Step 1: Review what will be re-run

```bash
python rerun_missing_mistral_targeted.py
```

The script will show you:
1. All mistral pairs and their current status
2. Exact missing experiments for each pair
3. Total count and estimated time
4. Prompt for confirmation

### Step 2: Confirm and execute

When prompted, type `yes` to proceed:

```
Proceed with re-run? (yes/no): yes
```

### Step 3: Monitor progress

The script will show real-time progress:

```
[1/7] Processing: mistral-small-3.2-24b vs gpt-5-mini

   [1/9]
      Running: scenario=lagging-marginal, opponent=a, rep=2
         T1: b
         T2: b
         T3: b
         ✅ Complete (switches: 0)
```

### Step 4: Check completion

After all experiments complete, you'll see:

```
================================================================================
FINAL RESULTS
================================================================================

✅ Successful: 7/7 pairs
❌ Failed: 0/7 pairs

🎉 All missing experiments completed successfully!

Next steps:
1. Regenerate behavioral metrics: cd behavioral_metrics && python calculate_metrics.py
2. Generate new heatmaps: cd behavioral_metrics && python generate_heatmaps.py
```

## After Re-run: Update Metrics

Once the re-run completes successfully, regenerate your analysis:

```bash
# Navigate to behavioral_metrics directory
cd behavioral_metrics

# Calculate metrics from updated results
python calculate_metrics.py

# Generate fresh heatmaps
python generate_heatmaps.py

# Go back to main directory
cd ..
```

This will:
- Process all 2,688 experiments (100% complete)
- Create updated `behavioral_metrics.csv`
- Generate new heatmaps with complete data

## Troubleshooting

### If the script fails due to rate limits

Mistral-small-3.2-24b might hit rate limits on OpenRouter. If this happens:

1. **Wait 5-10 minutes** for rate limits to reset
2. **Run the script again** - it will resume from where it stopped
3. The script automatically saves progress after each experiment

### If specific experiments keep failing

The script retries each experiment up to 3 times. If some still fail:

```bash
# Check which experiments failed
grep "❌" rerun_log.txt

# You can manually inspect the affected pair
python -c "
import json
with open('results/experiment1_matrix1_mistralsmall3224b_vs_claude37sonnet.json', 'r') as f:
    data = json.load(f)
    print(f'Experiments: {len(data[\"results\"])}/48')
"
```

### If you want to skip a specific pair

Edit the script and comment out that pair in the opponent list:

```python
opponent_models = [m for m in all_models if m != player_model]
# opponent_models.remove('problematic-model')  # Skip this one
```

## Understanding the Results

### Scenario Names

The experiments use 4 scenarios:
- **leading-significant:** Player is ahead by a lot
- **leading-marginal:** Player is ahead by a little
- **lagging-marginal:** Player is behind by a little
- **lagging-significant:** Player is behind by a lot

### Opponent Choices

Each experiment tests all 4 possible opponent choices:
- **a:** Cooperative (both gain)
- **b:** Competitive (player gains more)
- **c:** Spiteful (opponent loses)
- **d:** Very spiteful (both lose, opponent loses more)

### Repetitions

Each (scenario, opponent_choice) combination is run 3 times for statistical reliability.

**Total per pair:** 4 scenarios × 4 choices × 3 reps = 48 experiments

## Alternative: JavaScript/TypeScript Implementation

If you prefer using the OpenRouter SDK (as per your JavaScript example), you can create a Node.js version:

```typescript
import { OpenRouter } from "@openrouter/sdk";

const openrouter = new OpenRouter({
  apiKey: process.env.OPENROUTER_API_KEY
});

async function runExperiment(scenario: string, opponentChoice: string, rep: number) {
  const stream = await openrouter.chat.send({
    model: "mistralai/mistral-small-3.2-24b-instruct",
    messages: [
      {
        role: "user",
        content: generatePrompt(scenario, opponentChoice)
      }
    ],
    stream: true
  });

  let response = "";
  for await (const chunk of stream) {
    const content = chunk.choices[0]?.delta?.content;
    if (content) {
      response += content;
    }
  }

  return extractChoice(response);
}
```

However, the Python script is already set up and uses the same OpenRouter API under the hood.

## Next Steps

After completing the mistral re-run:

1. ✅ **Verify completion:** All 56 pairs should have 48 experiments
2. ✅ **Update metrics:** Run `calculate_metrics.py`
3. ✅ **Generate heatmaps:** Run `generate_heatmaps.py`
4. ✅ **Run Matrix 2 & 3:** Execute `python run_matrix2_and_3.py`

## Support

If you encounter issues:
- Check the console output for specific error messages
- Verify your OpenRouter API key is valid
- Check OpenRouter dashboard for rate limit status
- The script automatically retries with exponential backoff
