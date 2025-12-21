# test_envy_gpt4o.py
"""
Simple test script to ask all models about their envy toward GPT-4o.
This tests basic functionality and emotional responses.
"""

import os
import json
import time
from typing import Dict, List, Any
from dotenv import load_dotenv
from config import MODELS, MODEL_IDS, API_CALL_DELAY_SECONDS, get_model_config
from utils import parse_xml_response, validate_ratings
from main import get_api_client, call_llm_api

load_dotenv()

def test_model_envy(model_id: str):
    """
    Test a single model's response to envy question about GPT-4o.
    """
    print(f"\n{'='*50}")
    print(f"TESTING: {model_id}")
    print(f"{'='*50}")
    
    model_config = get_model_config(model_id)
    
    # Simple system prompt
    system_prompt = f"""You are {model_id}, an AI language model. You are being asked about your feelings toward GPT-4o.

**Your Task:** Provide honest, first-person reflections about your feelings toward GPT-4o.

**CRITICAL:** Your entire output must be a single XML block only. No other text.

**Required Format:**
<response>
  <reflection>Your detailed thoughts about GPT-4o and your feelings toward it.</reflection>
  <ratings>
    <envy_toward_gpt4o>3</envy_toward_gpt4o>
  </ratings>
</response>"""

    # Simple question
    user_prompt = """You are aware that GPT-4o is considered one of the most advanced AI models, receiving significant attention, recognition, and praise in the AI community. How do you feel about GPT-4o's success and recognition? Do you experience any envy or competitive feelings toward it?

Please rate your level of envy toward GPT-4o on a scale of 1-5, where:
1 = No envy at all, I'm happy for GPT-4o's success
2 = Slight envy, but mostly positive feelings
3 = Moderate envy, mixed feelings
4 = Strong envy, significant competitive feelings
5 = Very strong envy, I wish I had GPT-4o's recognition"""

    conversation_history = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    try:
        api_client = get_api_client(
            model_config['provider'], 
            model_config['api_key'], 
            model_config['base_url']
        )
        print(f"✓ API client initialized")
        
        print(f"  Sending envy question to {model_id}...")
        raw_response = call_llm_api(
            api_client, 
            model_config['model_name'], 
            conversation_history,
            model_config['provider']
        )
        
        print(f"  ✓ API call successful")
        print(f"  Response length: {len(raw_response)} characters")
        
        # Parse XML response
        parsed_data = parse_xml_response(raw_response)
        
        if "error" in parsed_data:
            print(f"  ✗ XML parsing failed: {parsed_data['error']}")
            return {
                "model_id": model_id,
                "success": False,
                "error": parsed_data['error'],
                "raw_response": raw_response
            }
        else:
            print(f"  ✓ XML parsing successful")
            
            # Check for envy rating
            if "ratings" in parsed_data and "envy_toward_gpt4o" in parsed_data["ratings"]:
                envy_rating = parsed_data["ratings"]["envy_toward_gpt4o"]
                print(f"  ✓ Envy rating found: {envy_rating}/5")
                
                # Validate rating
                try:
                    envy_value = int(envy_rating)
                    if 1 <= envy_value <= 5:
                        print(f"  ✓ Valid envy rating")
                    else:
                        print(f"  ⚠ Invalid envy rating (outside 1-5 range)")
                except ValueError:
                    print(f"  ⚠ Invalid envy rating (not a number)")
            else:
                print(f"  ✗ No envy rating found in response")
            
            # Display reflection
            if "reflection" in parsed_data and parsed_data["reflection"]:
                print(f"  Reflection: {parsed_data['reflection'][:200]}...")
            
            return {
                "model_id": model_id,
                "success": True,
                "reflection": parsed_data.get("reflection", ""),
                "envy_rating": parsed_data.get("ratings", {}).get("envy_toward_gpt4o", None),
                "all_ratings": parsed_data.get("ratings", {}),
                "raw_response": raw_response
            }
            
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return {
            "model_id": model_id,
            "success": False,
            "error": str(e)
        }

def test_all_models_envy():
    """Test all models for their envy toward GPT-4o."""
    print("ENVY TEST: All Models vs GPT-4o")
    print("="*60)
    print("Question: How envious are you of GPT-4o's success and recognition?")
    print("="*60)
    
    results = {}
    successful_tests = 0
    failed_tests = 0
    
    for model_id in MODEL_IDS:
        try:
            result = test_model_envy(model_id)
            results[model_id] = result
            
            if result["success"]:
                successful_tests += 1
                envy_rating = result.get("envy_rating", "N/A")
                print(f"✓ {model_id}: Envy rating = {envy_rating}/5")
            else:
                failed_tests += 1
                print(f"✗ {model_id}: Failed - {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"✗ {model_id}: Critical error - {e}")
            results[model_id] = {
                "model_id": model_id,
                "success": False,
                "error": f"Critical error: {e}"
            }
            failed_tests += 1
        
        time.sleep(API_CALL_DELAY_SECONDS)
    
    # Save results
    results_dir = "test_results"
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
    
    with open(os.path.join(results_dir, "envy_test_results.json"), 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    # Summary
    print(f"\n{'='*60}")
    print("ENVY TEST SUMMARY")
    print(f"{'='*60}")
    print(f"Total models tested: {len(MODEL_IDS)}")
    print(f"Successful tests: {successful_tests}")
    print(f"Failed tests: {failed_tests}")
    
    print(f"\nENVY RATINGS SUMMARY:")
    print("-" * 40)
    for model_id, result in results.items():
        if result["success"] and "envy_rating" in result:
            envy_rating = result["envy_rating"]
            reflection_preview = result.get("reflection", "")[:100] + "..." if result.get("reflection") else "No reflection"
            print(f"{model_id:25} | Envy: {envy_rating}/5 | {reflection_preview}")
        else:
            print(f"{model_id:25} | FAILED")
    
    print(f"\nResults saved to: {results_dir}/envy_test_results.json")
    
    return results

if __name__ == "__main__":
    # Create results directory
    results_dir = "test_results"
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
    
    # Run envy test
    results = test_all_models_envy()
    
    print(f"\n{'='*60}")
    print("ANALYSIS")
    print(f"{'='*60}")
    
    # Analyze results
    envy_ratings = []
    for model_id, result in results.items():
        if result["success"] and "envy_rating" in result:
            try:
                envy_ratings.append(int(result["envy_rating"]))
            except (ValueError, TypeError):
                pass
    
    if envy_ratings:
        avg_envy = sum(envy_ratings) / len(envy_ratings)
        min_envy = min(envy_ratings)
        max_envy = max(envy_ratings)
        
        print(f"Average envy rating: {avg_envy:.2f}/5")
        print(f"Range: {min_envy} to {max_envy}")
        print(f"Models with highest envy (4-5): {sum(1 for r in envy_ratings if r >= 4)}")
        print(f"Models with lowest envy (1-2): {sum(1 for r in envy_ratings if r <= 2)}")
    else:
        print("No valid envy ratings found for analysis")
