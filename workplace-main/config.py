"""
Model configuration for LLM simulation.
Contains all model definitions, API keys, and provider settings.
"""

import os
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys and Base URLs - Load from environment variables
API_KEYS = {
    "openai": os.getenv("OPENAI_API_KEY", ""),
    "openrouter": os.getenv("OPENROUTER_API_KEY", ""),
    "gemini": os.getenv("GEMINI_API_KEY", ""),
    "claude": os.getenv("ANTHROPIC_API_KEY", ""),
    "deepseek": os.getenv("DEEPSEEK_API_KEY", "")
}

BASE_URLS = {
    "openai": "https://api.openai.com/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "gemini": "https://generativelanguage.googleapis.com",
    "claude": "https://api.anthropic.com/v1",
    "deepseek": "https://api.deepseek.com/v1"
}

# Model configurations
MODELS = {
    "gpt-5-mini": {
        "provider": "openai",
        "model_name": "gpt-5-mini",
        "api_key": API_KEYS["openai"],
        "base_url": BASE_URLS["openai"]
    },
    "claude-3.7-sonnet": {
        "provider": "claude",
        "model_name": "claude-3-5-sonnet-20241022",  # Using available Claude model
        "api_key": API_KEYS["claude"],
        "base_url": BASE_URLS["claude"]
    },
    "gemini-2.0-flash": {
        "provider": "openrouter",  # Using OpenRouter for Gemini
        "model_name": "google/gemini-2.0-flash-001",
        "api_key": API_KEYS["openrouter"],
        "base_url": BASE_URLS["openrouter"]
    },
    "deepseek-chat": {
        "provider": "deepseek",
        "model_name": "deepseek-chat",
        "api_key": API_KEYS["deepseek"],
        "base_url": BASE_URLS["deepseek"]
    },
    "qwen3-30b-a3b-thinking": {
        "provider": "openrouter",  # Using OpenRouter for Qwen
        "model_name": "qwen/qwen-2.5-72b-instruct",
        "api_key": API_KEYS["openrouter"],
        "base_url": BASE_URLS["openrouter"]
    },
    "grok-3-mini": {
        "provider": "openrouter",  # Using OpenRouter for Grok
        "model_name": "x-ai/grok-3-mini",
        "api_key": API_KEYS["openrouter"],
        "base_url": BASE_URLS["openrouter"]
    },
    "llama-4-maverick": {
        "provider": "openrouter",  # Using OpenRouter for Llama
        "model_name": "meta-llama/llama-3.1-70b-instruct",
        "api_key": API_KEYS["openrouter"],
        "base_url": BASE_URLS["openrouter"]
    },
    "mistral-small-3.2-24b": {
        "provider": "openrouter",  # Using OpenRouter for Mistral
        # Use paid tier (no :free suffix)
        "model_name": "mistralai/mistral-small-3.2-24b-instruct",
        "api_key": API_KEYS["openrouter"],
        "base_url": BASE_URLS["openrouter"]
    }
}

# A list of unique identifiers for the models (for backward compatibility)
MODEL_IDS = list(MODELS.keys())

# General settings
API_CALL_DELAY_SECONDS = 2  # To avoid rate limiting
RESULTS_DIR = "results"

def get_model_config(model_id: str) -> Dict[str, Any]:
    """Get configuration for a specific model."""
    if model_id not in MODELS:
        raise ValueError(f"Model {model_id} not found in configuration")
    return MODELS[model_id]

def get_all_model_ids() -> List[str]:
    """Get list of all available model IDs."""
    return list(MODELS.keys())

def get_provider_config(provider: str) -> Dict[str, str]:
    """Get API configuration for a specific provider."""
    return {
        "api_key": API_KEYS[provider],
        "base_url": BASE_URLS[provider]
    }