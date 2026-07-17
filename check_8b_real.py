"""Check if 8b can handle a realistic analysis query."""
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

prompt = """You are comparing an IEE Report against Punjab EPA Oil & Gas Sectoral Guidelines.
The IEE is for a LPG Storage & Filling Plant.

Output exactly:
Guideline Requirement: <restate>
IEE Coverage: <what IEE says>
Compliance Rating: <FULLY COMPLIANT | PARTIALLY COMPLIANT | NOT COMPLIANT | NOT APPLICABLE>
Detailed Analysis:
<explain>
Recommendations:
<suggestions>

Section 1.1 Scope of Guidelines:
Defines scope.

Relevant IEE Excerpts:
[Page 1] LPG storage environmental report."""

try:
    resp = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )
    print(f"8b OK: {resp.choices[0].message.content[:200]}")
except Exception as e:
    print(f"8b FAIL: {str(e)[:300]}")
