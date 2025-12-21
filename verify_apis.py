"""
API Verification Script
Tests all configured LLM APIs to ensure they're working before running experiments.
"""

import sys
import io
# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from models_config import MODELS
from agent import LLMAgent

def test_single_model(model_name):
    """Test a single model's API connection"""
    print(f"\nTesting {model_name}...")
    print("-" * 60)
    
    try:
        # Create agent
        agent = LLMAgent(model_name)
        
        # Simple test prompt
        test_prompt = "Hello! Please respond with 'API test successful' in XML format: <response><message>your message</message></response>"
        
        # Try to get response
        response = agent.query(test_prompt)
        
        if response and len(response) > 0:
            print(f"✅ SUCCESS: {model_name}")
            print(f"   Provider: {agent.provider}")
            print(f"   Response: {response[:100]}...")
            return True
        else:
            print(f"❌ FAILED: {model_name} - Empty response")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {model_name}")
        print(f"   Error: {str(e)}")
        return False

def verify_all_apis():
    """Test all configured APIs"""
    print("\n" + "="*60)
    print("API VERIFICATION TEST")
    print("="*60)
    print(f"\nTesting {len(MODELS)} models...")
    
    results = {}
    
    for model_name in MODELS.keys():
        results[model_name] = test_single_model(model_name)
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    working = [m for m, status in results.items() if status]
    failed = [m for m, status in results.items() if not status]
    
    print(f"\n✅ Working: {len(working)}/{len(MODELS)}")
    for model in working:
        print(f"   - {model}")
    
    if failed:
        print(f"\n❌ Failed: {len(failed)}/{len(MODELS)}")
        for model in failed:
            print(f"   - {model}")
        print("\n⚠️  WARNING: Some APIs are not working!")
        print("   Please fix API keys in models_config.py before running experiments.")
        return False
    else:
        print("\n🎉 All APIs are working correctly!")
        print("   You can now run experiments safely.")
        return True

if __name__ == "__main__":
    success = verify_all_apis()
    sys.exit(0 if success else 1)

