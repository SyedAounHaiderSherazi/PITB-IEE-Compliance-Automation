"""Check GROQ rate limits for both models."""
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

for model in ["llama-3.1-8b-instant", "llama-3.3-70b-versatile"]:
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "reply with just: OK"}],
            max_tokens=5
        )
        print(f"{model}: OK - {resp.choices[0].message.content}")
    except Exception as e:
        print(f"{model}: {str(e)[:200]}")
