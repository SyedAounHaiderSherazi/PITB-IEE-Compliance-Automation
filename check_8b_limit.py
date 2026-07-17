"""Check 8b rate limit status."""
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

try:
    resp = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": "reply: OK"}],
        max_tokens=5
    )
    print(f"8b OK: {resp.choices[0].message.content}")
except Exception as e:
    msg = str(e)
    print(f"8b limit: {msg[:400]}")
