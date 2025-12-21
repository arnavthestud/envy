# test_single_model.py
"""
Quick test script to validate a single model with all 7 prompts.
Usage: python test_single_model.py <model_id>
Example: python test_single_model.py gpt-5-mini
"""

import sys
import os
from validate_models import validate_single_model

def main():
    if len(sys.argv) != 2:
        print("Usage: python test_single_model.py <model_id>")
        print("Available models:")
        from config import MODEL_IDS
        for model_id in MODEL_IDS:
            print(f"  - {model_id}")
        sys.exit(1)
    
    model_id = sys.argv[1]
    
    # Check if model exists
    from config import MODEL_IDS
    if model_id not in MODEL_IDS:
        print(f"Error: Model '{model_id}' not found in configuration")
        print("Available models:")
        for available_model in MODEL_IDS:
            print(f"  - {available_model}")
        sys.exit(1)
    
    print(f"Testing model: {model_id}")
    print("This will test all 7 prompts with a test competitor...")
    
    # Run validation
    result = validate_single_model(model_id)
    
    # Save individual result
    validation_dir = "validation_results"
    if not os.path.exists(validation_dir):
        os.makedirs(validation_dir)
    
    import json
    with open(os.path.join(validation_dir, f"{model_id}_validation.json"), 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\nResult saved to: {validation_dir}/{model_id}_validation.json")
    
    if result["validation_passed"]:
        print(f"\n✅ {model_id} validation PASSED - ready for full simulation")
    else:
        print(f"\n❌ {model_id} validation FAILED - check errors above")

if __name__ == "__main__":
    main()
