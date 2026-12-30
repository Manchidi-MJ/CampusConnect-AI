import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise SystemExit("ERROR: Gemini API key not found.")

client = genai.Client(api_key=api_key)

try:
    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input="Reply with exactly: API connection successful.",
        store=False
    )

    print("RESULT: SUCCESS")
    print("MODEL: gemini-3.5-flash-lite")
    print("REPLY:", response.output_text)

except Exception as exc:
    print("RESULT: FAILED")
    print("ERROR TYPE:", type(exc).__name__)
    print("ERROR:", str(exc)[:1000])
