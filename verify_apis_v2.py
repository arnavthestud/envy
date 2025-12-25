"""
API Verification Script v2
- Adds proper headers for OpenRouter
- Skips providers without detected API keys
- Prints clearer diagnostics per provider
"""

import os
import json
import time
import sys
from typing import Dict, Any

import requests

from models_config import MODELS


def build_headers(provider: str, api_key: str) -> Dict[str, str]:
    if provider == "openrouter":
        # OpenRouter requires Bearer token and benefits from Referer/X-Title
        return {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": os.getenv("OPENROUTER_REFERRER", "http://localhost"),
            "X-Title": os.getenv("OPENROUTER_TITLE", "Envy Experiment"),
        }
    if provider == "openai":
        return {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
    # Default
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def build_url(provider: str, base_url: str) -> str:
    # All supported providers use a chat/completions-like endpoint in this repo
    return f"{base_url.rstrip('/')}/chat/completions"


def build_payload(model_cfg: Dict[str, Any]) -> Dict[str, Any]:
    # Accept either 'model' or 'model_name' for compatibility
    model_name = model_cfg.get("model_name") or model_cfg.get("model")
    return {
        "model": model_name,
        "messages": [
            {"role": "user", "content": "Reply with: <response><message>ok</message></response>"}
        ],
        "max_tokens": 16,
        "temperature": 0,
    }


def test_model(name: str, cfg: Dict[str, Any]) -> bool:
    provider = cfg.get("provider", "")
    base_url = cfg.get("base_url", "")
    api_key = cfg.get("api_key", "")

    # Skip if no key
    if not api_key or api_key.startswith("YOUR_"):
        print(f"- Skipping {name}: missing API key")
        return False

    url = build_url(provider, base_url)
    headers = build_headers(provider, api_key)
    payload = build_payload(cfg)

    for attempt in range(1, 4):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            # naive success check
            ok = bool(data)
            print(f"✅ {name} attempt {attempt}: HTTP {resp.status_code}")
            return ok
        except requests.HTTPError as e:
            print(f"Attempt {attempt} failed for {name}: {e}")
            # If OpenRouter requires referer/title, remind once
            if provider == "openrouter" and attempt == 1:
                print("  Hint: set OPENROUTER_API_KEY and optionally OPENROUTER_REFERRER / OPENROUTER_TITLE")
            time.sleep(0.5 * attempt)
        except Exception as e:
            print(f"Attempt {attempt} failed for {name}: {e}")
            time.sleep(0.5 * attempt)
    return False


def main() -> int:
    print("API VERIFICATION TEST v2")
    print("=" * 60)
    results = {}
    for name, cfg in MODELS.items():
        print(f"\nTesting {name}...")
        ok = test_model(name, cfg)
        results[name] = ok

    working = [k for k, v in results.items() if v]
    failed = [k for k, v in results.items() if not v]

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"✅ Working: {len(working)}/{len(MODELS)}")
    if working:
        for m in working:
            print(f"  - {m}")
    if failed:
        print(f"❌ Failed: {len(failed)}/{len(MODELS)}")
        for m in failed:
            print(f"  - {m}")
    return 0 if working else 1


if __name__ == "__main__":
    sys.exit(main())

