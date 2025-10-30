# backend/test_openrouter.py
from dotenv import load_dotenv
load_dotenv()

import os
import requests

key = os.getenv("OPENROUTER_API_KEY")
if not key:
    print("OPENROUTER_API_KEY not found in environment.")
    raise SystemExit(1)

headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
payload = {
    "model": "mistralai/mistral-7b-instruct",
    "messages": [{"role": "user", "content": "Say hello in one sentence."}],
    "max_tokens": 50
}
resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=20)
print("status:", resp.status_code)
try:
    print(resp.json())
except Exception:
    print(resp.text)
