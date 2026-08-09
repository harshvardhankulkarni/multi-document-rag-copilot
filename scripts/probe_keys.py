"""probe_keys.py — check which free models each provider key can access.

Reads .env, hits each provider's models endpoint, prints the model names.
Never prints the keys. Run: env -u PYTHONPATH venv/Scripts/python scripts/probe_keys.py
"""

import json
import os
import urllib.request

from dotenv import load_dotenv

load_dotenv()

print("=== Google AI Studio (Gemini) models ===")
gemini_key = os.getenv("GEMINI_API_KEY", "")
if not gemini_key:
    print("GEMINI_API_KEY missing in .env")
else:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}"
    try:
        with urllib.request.urlopen(url, timeout=20) as resp:
            data = json.loads(resp.read().decode())
        for m in data.get("models", []):
            name = m.get("name", "").replace("models/", "")
            methods = m.get("supportedGenerationMethods", [])
            if "generateContent" in methods:
                print(f"  {name}")
    except Exception as e:
        print(f"  ERROR: {e}")

print("\n=== OpenAI models ===")
openai_key = os.getenv("OPENAI_API_KEY", "")
if not openai_key:
    print("OPENAI_API_KEY missing in .env")
else:
    req = urllib.request.Request(
        "https://api.openai.com/v1/models",
        headers={"Authorization": f"Bearer {openai_key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode())
        ids = sorted(m.get("id", "") for m in data.get("data", []))
        print(f"  {len(ids)} models. Sample:")
        for i in ids[:60]:
            print(f"  {i}")
    except Exception as e:
        print(f"  ERROR: {e}")