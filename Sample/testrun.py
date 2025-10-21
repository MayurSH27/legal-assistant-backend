import os, requests

GROQ_API_KEY = "your-key-here"
GROQ_MODEL = "mixtral-8x7b-32768"
prompt = "Test, respond with 'hello world'"

resp = requests.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    },
    json={
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
    }
)
print(resp.status_code, resp.text)
