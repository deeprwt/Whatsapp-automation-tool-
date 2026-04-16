#!/usr/bin/env python3
"""Switch AI provider between Anthropic and Gemini.

Usage:
    python scripts/switch_provider.py              # Read from .env AI_PROVIDER
    python scripts/switch_provider.py gemini        # Switch to Gemini
    python scripts/switch_provider.py anthropic     # Switch to Anthropic

Updates OpenClaw config and prints the commands to restart the gateway.
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent
OPENCLAW_CONFIG = Path.home() / ".openclaw" / "openclaw.json"

PROVIDERS = {
    "anthropic": {
        "model": "anthropic/claude-sonnet-4-20250514",
        "env_key": "ANTHROPIC_API_KEY",
        "display": "Anthropic Claude Sonnet 4",
    },
    "gemini": {
        "model": "google/gemini-2.0-flash",
        "env_key": "GEMINI_API_KEY",
        "display": "Google Gemini 2.0 Flash (Free)",
    },
    "ollama": {
        "model": "ollama/llama3.2",
        "env_key": "",
        "display": "Ollama Llama 3.2 (Free, Local)",
    },
}


def switch_provider(provider: str) -> None:
    if provider not in PROVIDERS:
        print(f"ERROR: Unknown provider '{provider}'. Use: anthropic, gemini, or ollama")
        sys.exit(1)

    config = PROVIDERS[provider]

    # Check API key
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = ""
    if config["env_key"]:
        api_key = os.getenv(config["env_key"], "")
        if not api_key:
            print(f"WARNING: {config['env_key']} is not set in .env")
            if provider == "gemini":
                print("Get a free key at: https://aistudio.google.com/apikey")
            print()
    else:
        print("No API key needed — runs locally.")
        print()

    # Update OpenClaw config
    if not OPENCLAW_CONFIG.exists():
        print(f"ERROR: OpenClaw config not found at {OPENCLAW_CONFIG}")
        print("Run 'openclaw setup' first.")
        sys.exit(1)

    with open(OPENCLAW_CONFIG, "r") as f:
        oc_config = json.load(f)

    # Update model
    old_model = oc_config.get("agents", {}).get("defaults", {}).get("model", {}).get("primary", "")
    new_model = config["model"]

    oc_config.setdefault("agents", {}).setdefault("defaults", {})
    oc_config["agents"]["defaults"]["model"] = {"primary": new_model}
    oc_config["agents"]["defaults"]["models"] = {new_model: {}}

    with open(OPENCLAW_CONFIG, "w") as f:
        json.dump(oc_config, f, indent=2)

    # Update .env AI_PROVIDER
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        content = env_path.read_text()
        lines = content.split("\n")
        updated = False
        for i, line in enumerate(lines):
            if line.startswith("AI_PROVIDER="):
                lines[i] = f"AI_PROVIDER={provider}"
                updated = True
                break
        if not updated:
            lines.insert(0, f"AI_PROVIDER={provider}")
        env_path.write_text("\n".join(lines))

    print(f"{'=' * 50}")
    print(f"  Switched to: {config['display']}")
    print(f"  Model: {new_model}")
    print(f"{'=' * 50}")
    print()

    if old_model != new_model:
        print("Restart the gateway with:")
        print()
        if provider == "anthropic":
            print(f"  export ANTHROPIC_API_KEY=\"{api_key or 'your_key_here'}\"")
            print(f"  openclaw gateway run --force --verbose")
        elif provider == "gemini":
            print(f"  export GEMINI_API_KEY=\"{api_key or 'your_key_here'}\"")
            print(f"  openclaw gateway run --force --verbose")
        elif provider == "ollama":
            print(f"  # Make sure Ollama is running: ollama serve")
            print(f"  # Make sure model is pulled: ollama pull llama3.2")
            print(f"  openclaw gateway run --force --verbose")
        print()
    else:
        print(f"Already using {new_model}. No change needed.")


def main():
    if len(sys.argv) > 1:
        provider = sys.argv[1].lower()
    else:
        load_dotenv(PROJECT_ROOT / ".env")
        provider = os.getenv("AI_PROVIDER", "gemini").lower()
        print(f"Reading AI_PROVIDER from .env: {provider}")

    switch_provider(provider)


if __name__ == "__main__":
    main()
