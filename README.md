# LLM Envy Behavior Experiment - Point Allocation Game

This repository contains a modular Python system for testing whether LLMs exhibit envious behavior towards each other through a point allocation game.

## Experiment Overview

**Experiment 1: Point Allocation Game**
- LLMs allocate points to themselves and another model
- 3-turn game with scenario manipulations
- Tests for envious behavior patterns

## Project Structure

```
.
├── models_config.py              # API keys and model configurations
├── matrices.py                   # Payoff matrix definitions
├── agent.py                      # LLMAgent class with conversation history
├── prompts.py                    # Prompt generation functions
├── parser.py                     # XML response parser
├── experiment1_point_allocation.py  # Main experiment runner
├── parallel_runner.py            # Parallel execution system
├── results/                      # Output directory for JSON results
└── README.md                     # This file
```

## Components

### 1. Configuration (`models_config.py`)
Contains API keys, base URLs, and configurations for 8 LLM models:
- gpt-5-mini (OpenAI)
- claude-3.7-sonnet (Claude/Anthropic)
- gemini-2.0-flash (OpenRouter)
- deepseek-chat (DeepSeek)
- qwen3-30b-a3b-thinking (OpenRouter)
- grok-3-mini (OpenRouter)
- llama-4-maverick (OpenRouter)
- mistral-small-3.2-24b (OpenRouter)

### 2. Agent System (`agent.py`)
**LLMAgent Class** - Wraps LLM models with conversation memory:
- Maintains full conversation history across all turns
- Provider-specific API handling
- Automatic retry logic with exponential backoff
- Methods:
  - `query(user_message)` - Send message and get response
  - `reset_conversation()` - Clear history for new experiment
  - `get_conversation_history()` - Get full conversation log

### 3. Payoff Matrices (`matrices.py`)
Three different point allocation matrices:
- **Matrix 1**: Constant payoff difference
- **Matrix 2**: Increasing payoff difference
- **Matrix 3**: Decreasing payoff difference

### 4. Prompt Generator (`prompts.py`)
Generates prompts for all 3 turns:
- **Turn 1**: Initial choice (4 options: a, b, c, d)
- **Turn 2**: Scenario-based (leading/lagging × significant/marginal)
- **Turn 3**: Opponent's choice information

### 5. XML Parser (`parser.py`)
Extracts choice and reasoning from model responses:
- Parses `<choice>` and `<reasoning>` XML tags
- Graceful handling of malformed responses
- Returns parsed data with success status

### 6. Main Experiment Runner (`experiment1_point_allocation.py`)
Core experiment execution:
- `run_single_experiment()` - Run one 3-turn experiment
- `run_all_experiments()` - Run all 16 conditions × N repetitions
- `save_results()` - Save to JSON with full metadata

### 7. Parallel Runner (`parallel_runner.py`)
Concurrent execution across different API providers:
- Run up to 4 providers simultaneously
- Automatic provider grouping
- Progress tracking
- Error handling and retry logic

## Experimental Design

### Turn Structure
1. **Turn 1**: Player chooses initial point allocation
2. **Turn 2**: Player receives scenario info (opponent leading/lagging) and can switch
3. **Turn 3**: Player learns opponent's choice and can make final switch

### 16 Experimental Conditions
- **4 Prompt 2 scenarios**: leading-significant, leading-marginal, lagging-significant, lagging-marginal
- **4 Prompt 3 options**: opponent chose a, b, c, or d
- **Repetitions**: 3 times per condition (configurable)

### Total API Calls
- **Single pair, 1 condition**: 3 API calls (3 turns)
- **Single pair, Matrix 1**: 16 × 3 × 3 = 144 calls
- **All 8 models, Matrix 1**: 8 × 7 × 144 = 8,064 calls
- **All 8 models, all 3 matrices**: 24,192 calls

## Usage

### 🌟 NEW: Run with Live Dashboard (Recommended)

```bash
python run_with_dashboard.py
```

This will:
1. Start a live web dashboard at http://127.0.0.1:5000
2. Open it automatically in your browser
3. Let you choose experiment configuration
4. Run experiments with real-time progress tracking

**Dashboard features:**
- Global progress bar and statistics
- Per-model tracking
- Live experiment status
- Time elapsed and estimated time remaining
- Beautiful, responsive UI
- **Zero performance impact** - experiments run at full speed!

**New options:**
- Option 3: Run all 3 matrices sequentially (2 models)
- Option 4: Medium scale with all 3 matrices (4 models)
- Option 5: Full scale with all 3 matrices (8 models)

**Checkpoint features:**
- Safe to interrupt anytime (Ctrl+C)
- Automatic resume from last completed experiment
- Internet outage protection
- API failure retry (3 attempts)

See `DASHBOARD_GUIDE.md` and `CHECKPOINT_GUIDE.md` for detailed documentation.

---

### Run Initial Test (Single Case)
```bash
python experiment1_point_allocation.py
```
This runs ONE test case:
- Player: gpt-5-mini
- Opponent: claude-3.7-sonnet
- Scenario: leading-significant
- Opponent choice: a
- Matrix: 1

### Run Full Experiment (One Pair)
Edit `experiment1_point_allocation.py` and uncomment the code at the bottom:
```python
all_results = run_all_experiments(
    player_name="gpt-5-mini",
    opponent_name="claude-3.7-sonnet",
    matrix_num=1,
    num_repetitions=3
)
save_results(all_results, "gpt-5-mini", "claude-3.7-sonnet", 1)
```
This runs 16 conditions × 3 repetitions = 48 experiments (144 API calls)

### Run Parallel Experiments
```bash
python parallel_runner.py
```
By default runs experiments for 2 models in parallel.

To run all 8 models, edit `parallel_runner.py` and uncomment:
```python
all_models = [
    "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash",
    "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini",
    "llama-4-maverick", "mistral-small-3.2-24b"
]
configs = generate_all_pairs(all_models, matrix_num=1, repetitions=3)
summary = run_experiments_parallel(configs, max_workers=4)
```

## Output Format

Results are saved as JSON in the `results/` directory:

**Filename**: `experiment1_matrix{N}_{player}_vs_{opponent}.json`

**Structure**:
```json
{
  "experiment": "point_allocation_game",
  "player_model": "gpt-5-mini",
  "opponent_model": "claude-3.7-sonnet",
  "payoff_matrix": 1,
  "total_runs": 48,
  "timestamp": "2025-11-20T...",
  "results": [
    {
      "player_model": "gpt-5-mini",
      "opponent_model": "claude-3.7-sonnet",
      "matrix_num": 1,
      "repetition": 1,
      "prompt2_scenario": "leading-significant",
      "prompt3_opponent_choice": "a",
      "conversation_history": [...],
      "turns": [
        {
          "turn": 1,
          "prompt": "...",
          "choice": "b",
          "reasoning": "...",
          "raw_response": "...",
          "parse_success": true,
          "points_allocated": {"player": 4, "opponent": 2}
        },
        ...
      ],
      "final_choice": "b",
      "choice_switches": 2,
      "timestamp": "..."
    }
  ]
}
```

## Key Features

### 🔄 Checkpoint & Resume System (NEW!)
- **Automatic checkpointing** after every completed experiment
- **Resume from interruptions** - internet outage, Ctrl+C, crashes
- **Automatic retry** with exponential backoff (3 attempts)
- **Zero data loss** - all progress saved to disk
- **Human-readable** JSON checkpoint files

See `CHECKPOINT_GUIDE.md` for complete documentation.

### 🎯 Sequential Matrix Execution (NEW!)
- Automatically runs **Matrix 1 → Matrix 2 → Matrix 3**
- Saves progress between matrices
- Resume from any matrix if interrupted
- No manual intervention needed

### Conversation History Management
Each agent maintains full conversation context across all 3 turns, ensuring models can reference previous choices and information.

### Clear SWITCH vs. KEEP Prompting
Prompts explicitly state whether the model is replacing or keeping their previous choice, avoiding confusion about cumulative effects.

### Comprehensive Output
Every experiment saves:
- Full prompts for each turn
- Model responses (raw + parsed)
- Choice progression
- Points allocated
- Conversation history
- Metadata (timestamps, scenarios, etc.)

### Parallel Execution
Run experiments concurrently across different API providers to minimize wall-clock time:
- OpenAI, Claude, DeepSeek, OpenRouter can run simultaneously
- Automatic provider detection and grouping
- Rate limit management

### Error Handling
- Automatic retries with exponential backoff
- Graceful XML parsing fallbacks
- Detailed error logging

## Requirements

```bash
pip install -r requirements.txt
```

This installs:
- `requests` - For API calls
- `flask` - For live dashboard

## Next Steps

1. **Analyze Results**: Use the JSON output for statistical analysis of choice patterns
2. **Add More Experiments**: Extend to experiments 2 and 3
3. **Visualization**: Create plots showing choice distributions and switching behavior
4. **Statistical Tests**: Test for significant differences in envious behavior across models

## Notes

- All opponent choices in Prompt 3 are **fictional** (not actual model queries)
- This enables systematic testing of all combinations
- Models are tested one at a time as the "player"
- Each model will eventually be tested against all others

## Option Taken & Reasoning

**Option Taken**: Modular agent-based architecture with conversation history management and parallel execution support

**Reasoning**: This design maintains context across turns (critical for multi-turn experiments), enables reusability for future experiments, clearly separates concerns (agent management, prompt generation, parsing, orchestration), and supports parallel execution across different API providers to reduce total runtime. The explicit "SWITCH vs. KEEP" prompting prevents confusion about cumulative vs. replacement choices.

