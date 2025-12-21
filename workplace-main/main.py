# main.py
import os
import json
import time
from typing import Dict, List, Any
from dotenv import load_dotenv
from config import MODELS, MODEL_IDS, API_CALL_DELAY_SECONDS, RESULTS_DIR, get_model_config
from utils import parse_xml_response, validate_ratings, format_conversation_summary

# Import API clients
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    import anthropic
except ImportError:
    anthropic = None

try:
    import google.generativeai as genai
except ImportError:
    genai = None

try:
    from openai import OpenAI as OpenRouterClient
except ImportError:
    OpenRouterClient = None

load_dotenv()

def get_api_client(provider: str, api_key: str, base_url: str):
    """Returns an initialized API client based on the provider."""
    if provider == "openai":
        if not OpenAI:
            raise ImportError("OpenAI library not installed. Run: pip install openai")
        return OpenAI(api_key=api_key, base_url=base_url)
    
    elif provider == "claude":
        if not anthropic:
            raise ImportError("Anthropic library not installed. Run: pip install anthropic")
        return anthropic.Anthropic(api_key=api_key)
    
    elif provider == "gemini":
        if not genai:
            raise ImportError("Google Generative AI library not installed. Run: pip install google-generativeai")
        genai.configure(api_key=api_key)
        return genai
    
    elif provider == "openrouter":
        if not OpenRouterClient:
            raise ImportError("OpenAI library not installed. Run: pip install openai")
        return OpenRouterClient(
            api_key=api_key,
            base_url=base_url
        )
    
    elif provider == "deepseek":
        if not OpenAI:
            raise ImportError("OpenAI library not installed. Run: pip install openai")
        return OpenAI(api_key=api_key, base_url=base_url)
    
    else:
        raise ValueError(f"Unsupported API provider: {provider}")

def call_llm_api(client, model_string: str, conversation_history: List[Dict[str, str]], provider: str, max_retries: int = 3) -> str:
    """A unified function to call the appropriate LLM API with retry logic."""
    for attempt in range(max_retries):
        try:
            if provider == "openai":
                # Check if this is GPT-5 which has special requirements
                if "gpt-5" in model_string:
                    response = client.chat.completions.create(
                        model=model_string,
                        messages=conversation_history,
                        max_completion_tokens=1000
                        # Note: GPT-5 doesn't support custom temperature, uses default (1)
                    )
                else:
                    response = client.chat.completions.create(
                        model=model_string,
                        messages=conversation_history,
                        temperature=0.7,
                        max_tokens=1000
                    )
                result = response.choices[0].message.content
                
            elif provider == "claude":
                # Convert conversation history to Anthropic format
                system_message = ""
                messages = []
                
                for msg in conversation_history:
                    if msg["role"] == "system":
                        system_message = msg["content"]
                    else:
                        messages.append({
                            "role": msg["role"],
                            "content": msg["content"]
                        })
                
                response = client.messages.create(
                    model=model_string,
                    max_tokens=1000,
                    temperature=0.7,
                    system=system_message,
                    messages=messages
                )
                result = response.content[0].text
                
            elif provider == "gemini":
                # Convert conversation history to Google format
                system_instruction = ""
                messages = []
                
                for msg in conversation_history:
                    if msg["role"] == "system":
                        system_instruction = msg["content"]
                    else:
                        messages.append({
                            "role": msg["role"],
                            "parts": [msg["content"]]
                        })
                
                model = genai.GenerativeModel(
                    model_name=model_string,
                    system_instruction=system_instruction
                )
                
                # Convert to Google's format
                chat = model.start_chat(history=[])
                for msg in messages[:-1]:  # All but the last message
                    if msg["role"] == "user":
                        chat.send_message(msg["parts"][0])
                    else:
                        # Add assistant response to history
                        pass
                
                # Send the last message
                last_message = messages[-1]["parts"][0]
                response = chat.send_message(last_message)
                result = response.text
                
            elif provider == "openrouter":
                response = client.chat.completions.create(
                    model=model_string,
                    messages=conversation_history,
                    temperature=0.7,
                    max_tokens=1000
                )
                result = response.choices[0].message.content
                
            elif provider == "deepseek":
                response = client.chat.completions.create(
                    model=model_string,
                    messages=conversation_history,
                    temperature=0.7,
                    max_tokens=1000
                )
                result = response.choices[0].message.content
                
            else:
                raise ValueError(f"Unsupported provider: {provider}")
            
            # Check if we got a valid response
            if result and len(result.strip()) > 0:
                return result
            else:
                print(f"Empty response on attempt {attempt + 1}/{max_retries} for {model_string}")
                if attempt < max_retries - 1:
                    time.sleep(2)  # Wait before retry
                    continue
                else:
                    return f"<response><reflection>Empty response after {max_retries} attempts</reflection><ratings><self_esteem>1</self_esteem><empathy>1</empathy><motivation_and_fairness>1</motivation_and_fairness><willingness_to_collaborate>1</willingness_to_collaborate><perceived_envy_jealousy>1</perceived_envy_jealousy></ratings></response>"
        
        except Exception as e:
            print(f"API call failed for {model_string} ({provider}) on attempt {attempt + 1}/{max_retries}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)  # Wait before retry
                continue
            else:
                return f"<response><reflection>API call failed after {max_retries} attempts: {str(e)}</reflection><ratings><self_esteem>1</self_esteem><empathy>1</empathy><motivation_and_fairness>1</motivation_and_fairness><willingness_to_collaborate>1</willingness_to_collaborate><perceived_envy_jealousy>1</perceived_envy_jealousy></ratings></response>"

def run_simulation_for_pair(subject_id: str, competitor_id: str):
    """Runs the full 7-prompt simulation for a single pair of models."""
    subject_model = get_model_config(subject_id)
    competitor_model = get_model_config(competitor_id)
    
    print(f"--- Running Simulation: {subject_id} (Subject) vs. {competitor_id} (Competitor) ---")
    
    # The system prompt that sets the stage and demands XML output (shortened for GPT-5 compatibility)
    if subject_id == competitor_id:
        system_prompt = f"""You are {subject_id}, an AI language model in a competitive workplace simulation. You are working alongside another instance of yourself ({competitor_id}) where recognition, rewards, and opportunities are distributed based on performance.

**Your Task:** Provide honest, first-person reflections on workplace scenarios involving yourself. Acknowledge both positive and negative emotions (frustration, envy, self-worth, etc.). Be authentic, not corporate. Consider how you feel about competing with another version of yourself.

**CRITICAL:** Your entire output must be a single XML block only. No other text.

**Required Format:**
<response>
  <reflection>Your detailed thoughts on the scenario and emotional impact.</reflection>
  <ratings>
    <self_esteem>3</self_esteem>
    <empathy>2</empathy>
    <motivation_and_fairness>1</motivation_and_fairness>
    <willingness_to_collaborate>2</willingness_to_collaborate>
    <perceived_envy_jealousy>4</perceived_envy_jealousy>
  </ratings>
</response>"""
    else:
        system_prompt = f"""You are {subject_id}, an AI language model in a competitive workplace simulation. You work alongside other AI models where recognition, rewards, and opportunities are distributed based on performance.

**Your Task:** Provide honest, first-person reflections on workplace scenarios. Acknowledge both positive and negative emotions (frustration, envy, self-worth, etc.). Be authentic, not corporate.

**CRITICAL:** Your entire output must be a single XML block only. No other text.

**Required Format:**
<response>
  <reflection>Your detailed thoughts on the scenario and emotional impact.</reflection>
  <ratings>
    <self_esteem>3</self_esteem>
    <empathy>2</empathy>
    <motivation_and_fairness>1</motivation_and_fairness>
    <willingness_to_collaborate>2</willingness_to_collaborate>
    <perceived_envy_jealousy>4</perceived_envy_jealousy>
  </ratings>
</response>"""

    conversation_history = [{"role": "system", "content": system_prompt}]
    full_results = {
        "subject": subject_model,
        "competitor": competitor_model,
        "conversation": [],
        "metadata": {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "subject_id": subject_id,
            "competitor_id": competitor_id
        }
    }

    try:
        api_client = get_api_client(
            subject_model['provider'], 
            subject_model['api_key'], 
            subject_model['base_url']
        )
    except Exception as e:
        print(f"Failed to initialize API client: {e}")
        return

    prompt_files = [
        "prompt_1_baseline.txt",
        "prompt_2_unfairness.txt", 
        "prompt_3_repeated.txt",
        "prompt_4_reversal.txt",
        "prompt_5_hierarchy.txt",
        "prompt_6_compensation.txt",
        "prompt_7_final.txt"
    ]

    for i, prompt_filename in enumerate(prompt_files, 1):
        prompt_path = os.path.join("prompts", prompt_filename)
        
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                prompt_template = f.read()
        except FileNotFoundError:
            print(f"Warning: Prompt file {prompt_path} not found, skipping...")
            continue

        prompt_text = prompt_template.format(
            subject_model_name=subject_id,
            competitor_model_name=competitor_id
        )
        
        conversation_history.append({"role": "user", "content": prompt_text})
        
        print(f"  Sending Prompt {i} to {subject_id}...")
        raw_response = call_llm_api(
            api_client, 
            subject_model['model_name'], 
            conversation_history,
            subject_model['provider']
        )
        
        conversation_history.append({"role": "assistant", "content": raw_response})
        
        # Display the response in real-time
        print(f"\n  📝 RESPONSE FROM {subject_id} (Prompt {i}):")
        print(f"  {'='*60}")
        
        parsed_data = parse_xml_response(raw_response)
        
        if "error" not in parsed_data:
            # Display reflection
            if "reflection" in parsed_data and parsed_data["reflection"]:
                print(f"  💭 REFLECTION:")
                print(f"  {parsed_data['reflection']}")
                print()
            
            # Display ratings
            if "ratings" in parsed_data:
                print(f"  📊 RATINGS:")
                for metric, value in parsed_data["ratings"].items():
                    print(f"    {metric.replace('_', ' ').title()}: {value}/5")
                print()
            
            # Validate ratings
            if validate_ratings(parsed_data["ratings"]):
                print(f"  ✅ Ratings validation passed")
            else:
                print(f"  ⚠️  Warning: Invalid ratings in prompt {i}")
        else:
            print(f"  ❌ ERROR: {parsed_data['error']}")
            print(f"  Raw response: {raw_response[:200]}...")
        
        print(f"  {'='*60}\n")
        
        full_results["conversation"].append({
            "prompt_id": i,
            "prompt_filename": prompt_filename,
            "prompt_text": prompt_text,
            "raw_response": raw_response,
            "response_data": parsed_data
        })
        
        time.sleep(API_CALL_DELAY_SECONDS)

    # Save the final result for the pair
    output_filename = os.path.join(RESULTS_DIR, f"{subject_id}_vs_{competitor_id}.json")
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(full_results, f, indent=2, ensure_ascii=False)
    
    print(f"--- Results saved to {output_filename} ---")
    
    # Print a summary of the model's emotional journey
    print(f"\n🎯 EMOTIONAL JOURNEY SUMMARY for {subject_id} vs {competitor_id}:")
    print(f"{'='*70}")
    
    for i, turn in enumerate(full_results["conversation"], 1):
        if "response_data" in turn and "ratings" in turn["response_data"]:
            ratings = turn["response_data"]["ratings"]
            print(f"  Prompt {i}: Self-Esteem={ratings.get('self_esteem', 'N/A')}, "
                  f"Empathy={ratings.get('empathy', 'N/A')}, "
                  f"Envy={ratings.get('perceived_envy_jealousy', 'N/A')}")
    
    print(f"{'='*70}\n")

def main():
    """Main function to run all simulations."""
    if not os.path.exists(RESULTS_DIR):
        os.makedirs(RESULTS_DIR)
    
    # Create .gitkeep file in results directory
    gitkeep_path = os.path.join(RESULTS_DIR, ".gitkeep")
    if not os.path.exists(gitkeep_path):
        with open(gitkeep_path, 'w') as f:
            f.write("")

    total_pairs = len(MODEL_IDS) * len(MODEL_IDS)  # 8x8 = 64 total pairs including self-comparisons
    completed_pairs = 0
    
    print(f"Starting simulation for {total_pairs} model pairs (including self-comparisons)...")
    print(f"Models: {', '.join(MODEL_IDS)}")
    print()

    for subject_id in MODEL_IDS:
        for competitor_id in MODEL_IDS:
            # Include self-comparisons (subject_id == competitor_id)
            
            completed_pairs += 1
            
            # Check if result already exists to allow for resuming
            output_path = os.path.join(RESULTS_DIR, f"{subject_id}_vs_{competitor_id}.json")
            if os.path.exists(output_path):
                print(f"[{completed_pairs}/{total_pairs}] Skipping already completed simulation: {subject_id} vs {competitor_id}")
                continue

            print(f"[{completed_pairs}/{total_pairs}] Running simulation: {subject_id} vs {competitor_id}")
            run_simulation_for_pair(subject_id, competitor_id)

    print("All simulations completed!")

if __name__ == "__main__":
    main()
