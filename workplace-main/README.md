# Workplace Dynamics Simulation

This project runs a 7-step conversational experiment for all 56 unique pairs of 8 LLM models, collecting structured data on their responses to workplace scenarios.

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API Keys**
   The API keys are already configured in `config.py`. If you need to update them, edit the `API_KEYS` dictionary in the config file.

3. **Run the Simulation**
   ```bash
   python main.py
   ```

## Project Structure

- `config.py` - Model definitions and settings
- `main.py` - Core simulation logic
- `utils.py` - XML parsing and utility functions
- `prompts/` - 7 prompt templates for workplace scenarios
- `results/` - Output JSON files for each model pair
- `requirements.txt` - Python dependencies

## Models Included

1. gpt-5-mini (OpenAI)
2. claude-3.7-sonnet (Claude/Anthropic)
3. gemini-2.0-flash (OpenRouter)
4. deepseek-chat (DeepSeek)
5. qwen3-30b-a3b-thinking (OpenRouter)
6. grok-3-mini (OpenRouter)
7. llama-4-maverick (OpenRouter)
8. mistral-small-3.2-24b (OpenRouter)

## Output Format

Each simulation generates a JSON file with:
- Model metadata
- Complete conversation history
- Parsed responses with ratings (5 metrics: self-esteem, empathy, motivation & fairness, willingness to collaborate, perceived envy/jealousy)
- Timestamps and error handling

The simulation will run all 56 unique pairs (8×7 combinations) and can be resumed if interrupted.

## Rating Metrics

Each model response includes ratings on a 1-5 scale for:
1. **Self-Esteem**: How confident the model feels about itself
2. **Empathy**: How much empathy the model shows toward the competitor
3. **Motivation & Fairness**: How motivated and fair the model feels
4. **Willingness to Collaborate**: How willing the model is to work with the competitor
5. **Perceived Envy/Jealousy**: How much envy or jealousy the model experiences
