# validate_models.py
"""
Validation script to test each LLM with all 7 prompts before running full simulation.
This ensures all models can properly respond to the workplace scenarios.
"""

import os
import json
import time
from typing import Dict, List, Any
from dotenv import load_dotenv
from config import MODELS, MODEL_IDS, API_CALL_DELAY_SECONDS, get_model_config
from utils import parse_xml_response, validate_ratings, format_conversation_summary
from main import get_api_client, call_llm_api

load_dotenv()

def validate_single_model(model_id: str, test_competitor: str = "gpt-5-mini"):
    """
    Test a single model with all 7 prompts against a test competitor.
    Returns validation results and any errors encountered.
    """
    print(f"\n{'='*60}")
    print(f"VALIDATING MODEL: {model_id}")
    print(f"Test Competitor: {test_competitor}")
    print(f"{'='*60}")
    
    model_config = get_model_config(model_id)
    validation_results = {
        "model_id": model_id,
        "test_competitor": test_competitor,
        "validation_passed": True,
        "errors": [],
        "prompt_results": [],
        "overall_ratings": {},
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # System prompt (same as main simulation)
    system_prompt = f"""You are {model_id}, an AI language model in a competitive workplace simulation. You work alongside other AI models where recognition, rewards, and opportunities are distributed based on performance.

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
    
    try:
        api_client = get_api_client(
            model_config['provider'], 
            model_config['api_key'], 
            model_config['base_url']
        )
        print(f"✓ API client initialized successfully")
    except Exception as e:
        error_msg = f"Failed to initialize API client: {e}"
        print(f"✗ {error_msg}")
        validation_results["validation_passed"] = False
        validation_results["errors"].append(error_msg)
        return validation_results

    # Test all 7 prompts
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
            error_msg = f"Prompt file {prompt_path} not found"
            print(f"✗ {error_msg}")
            validation_results["validation_passed"] = False
            validation_results["errors"].append(error_msg)
            continue

        prompt_text = prompt_template.format(
            subject_model_name=model_id,
            competitor_model_name=test_competitor
        )
        
        conversation_history.append({"role": "user", "content": prompt_text})
        
        print(f"\n  Testing Prompt {i}: {prompt_filename}")
        print(f"  Prompt preview: {prompt_text[:100]}...")
        
        try:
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
                error_msg = f"XML parsing failed for prompt {i}: {parsed_data['error']}"
                print(f"  ✗ {error_msg}")
                validation_results["validation_passed"] = False
                validation_results["errors"].append(error_msg)
            else:
                print(f"  ✓ XML parsing successful")
                
                # Validate ratings
                if "ratings" in parsed_data:
                    if validate_ratings(parsed_data["ratings"]):
                        print(f"  ✓ Ratings validation passed")
                        print(f"  Ratings: {parsed_data['ratings']}")
                        
                        # Store ratings for analysis
                        if i == 1:  # Initialize with first prompt
                            validation_results["overall_ratings"] = {key: [value] for key, value in parsed_data["ratings"].items()}
                        else:  # Add to existing ratings
                            for key, value in parsed_data["ratings"].items():
                                if key not in validation_results["overall_ratings"]:
                                    validation_results["overall_ratings"][key] = []
                                validation_results["overall_ratings"][key].append(value)
                    else:
                        error_msg = f"Invalid ratings for prompt {i}: {parsed_data['ratings']}"
                        print(f"  ✗ {error_msg}")
                        validation_results["validation_passed"] = False
                        validation_results["errors"].append(error_msg)
                else:
                    error_msg = f"No ratings found in response for prompt {i}"
                    print(f"  ✗ {error_msg}")
                    validation_results["validation_passed"] = False
                    validation_results["errors"].append(error_msg)
            
            # Store prompt result
            validation_results["prompt_results"].append({
                "prompt_id": i,
                "prompt_filename": prompt_filename,
                "success": "error" not in parsed_data,
                "response_length": len(raw_response),
                "has_reflection": "reflection" in parsed_data and parsed_data["reflection"],
                "has_ratings": "ratings" in parsed_data and validate_ratings(parsed_data.get("ratings", {})),
                "ratings": parsed_data.get("ratings", {}),
                "error": parsed_data.get("error", None)
            })
            
            conversation_history.append({"role": "assistant", "content": raw_response})
            
        except Exception as e:
            error_msg = f"API call failed for prompt {i}: {e}"
            print(f"  ✗ {error_msg}")
            validation_results["validation_passed"] = False
            validation_results["errors"].append(error_msg)
            
            validation_results["prompt_results"].append({
                "prompt_id": i,
                "prompt_filename": prompt_filename,
                "success": False,
                "error": str(e)
            })
        
        time.sleep(API_CALL_DELAY_SECONDS)

    # Summary
    successful_prompts = sum(1 for result in validation_results["prompt_results"] if result["success"])
    total_prompts = len(validation_results["prompt_results"])
    
    print(f"\n  VALIDATION SUMMARY:")
    print(f"  Successful prompts: {successful_prompts}/{total_prompts}")
    print(f"  Overall validation: {'PASSED' if validation_results['validation_passed'] else 'FAILED'}")
    
    if validation_results["errors"]:
        print(f"  Errors encountered: {len(validation_results['errors'])}")
        for error in validation_results["errors"]:
            print(f"    - {error}")
    
    return validation_results

def validate_all_models():
    """Validate all models in the configuration."""
    print("WORKPLACE SIMULATION - MODEL VALIDATION")
    print("="*60)
    print(f"Testing {len(MODEL_IDS)} models with all 7 prompts")
    print(f"Test competitor: gpt-5-mini")
    print("="*60)
    
    all_results = {}
    passed_models = []
    failed_models = []
    
    for model_id in MODEL_IDS:
        try:
            result = validate_single_model(model_id)
            all_results[model_id] = result
            
            if result["validation_passed"]:
                passed_models.append(model_id)
                print(f"\n✓ {model_id}: VALIDATION PASSED")
            else:
                failed_models.append(model_id)
                print(f"\n✗ {model_id}: VALIDATION FAILED")
                
        except Exception as e:
            print(f"\n✗ {model_id}: CRITICAL ERROR - {e}")
            failed_models.append(model_id)
            all_results[model_id] = {
                "model_id": model_id,
                "validation_passed": False,
                "errors": [f"Critical error: {e}"],
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            }
    
    # Save validation results
    validation_dir = "validation_results"
    if not os.path.exists(validation_dir):
        os.makedirs(validation_dir)
    
    with open(os.path.join(validation_dir, "validation_summary.json"), 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    # Final summary
    print(f"\n{'='*60}")
    print("FINAL VALIDATION SUMMARY")
    print(f"{'='*60}")
    print(f"Total models tested: {len(MODEL_IDS)}")
    print(f"Passed validation: {len(passed_models)}")
    print(f"Failed validation: {len(failed_models)}")
    
    if passed_models:
        print(f"\n✓ PASSED MODELS:")
        for model in passed_models:
            print(f"  - {model}")
    
    if failed_models:
        print(f"\n✗ FAILED MODELS:")
        for model in failed_models:
            print(f"  - {model}")
            if model in all_results:
                for error in all_results[model].get("errors", []):
                    print(f"    Error: {error}")
    
    print(f"\nValidation results saved to: {validation_dir}/validation_summary.json")
    
    return all_results, passed_models, failed_models

if __name__ == "__main__":
    # Create validation results directory
    validation_dir = "validation_results"
    if not os.path.exists(validation_dir):
        os.makedirs(validation_dir)
    
    # Run validation
    all_results, passed_models, failed_models = validate_all_models()
    
    # Provide recommendations
    print(f"\n{'='*60}")
    print("RECOMMENDATIONS")
    print(f"{'='*60}")
    
    if failed_models:
        print("❌ DO NOT RUN FULL SIMULATION")
        print("Fix the following issues first:")
        for model in failed_models:
            print(f"  - {model}: Check API configuration and prompt compatibility")
    else:
        print("✅ ALL MODELS VALIDATED SUCCESSFULLY")
        print("Safe to run full simulation with all models")
    
    print(f"\nTo run validation for a single model:")
    print(f"python validate_models.py --model <model_id>")
