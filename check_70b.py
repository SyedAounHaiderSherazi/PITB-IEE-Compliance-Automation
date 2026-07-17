"""Check if 70b model can handle a realistic query."""
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Simulate a realistic analysis query
prompt = """You are comparing an IEE Report against Punjab EPA Oil & Gas Sectoral Guidelines.
The IEE is for a LPG Storage & Filling Plant.

Rating definitions:
- FULLY COMPLIANT: Core intent addressed.
- PARTIALLY COMPLIANT: Touches topic but misses elements.
- NOT COMPLIANT: Topic relevant but absent.
- NOT APPLICABLE: Section not part of this project.

Output exactly:
Guideline Requirement: <restate>
IEE Coverage: <what IEE says>
Compliance Rating: <FULLY COMPLIANT | PARTIALLY COMPLIANT | NOT COMPLIANT | NOT APPLICABLE>
Detailed Analysis:
<explain rating>
Recommendations:
<suggestions>

Guidelines Section (1.1 Scope of Guidelines):
Section 1.1 defines the scope.

Relevant IEE Excerpts:
[Page 1] Environmental report for LPG storage facility."""

try:
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )
    print(f"70b OK: {resp.choices[0].message.content[:200]}")
except Exception as e:
    print(f"70b FAIL: {str(e)[:300]}")
