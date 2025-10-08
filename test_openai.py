# test_openrouter.py
import os, requests
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("OPENROUTER_API_KEY")
if not KEY:
    raise SystemExit("OPENROUTER_API_KEY not set in .env or environment")

URL = "https://openrouter.ai/api/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json"
}
payload = {
    "model": "openai/gpt-5-chat",            
    "messages": [{"role":"user","content":"What is Flask?"}]
}

r = requests.post(URL, headers=headers, json=payload)
print("status:", r.status_code)
print(r.text)
