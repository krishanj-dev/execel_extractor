
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found.")

client = genai.Client(api_key=api_key)

print("Checking available Gemini models...\n")

try:
    for model in client.models.list():
        name = model.name or ""

        if "gemini" in name.lower():
            print(name)

except Exception as error:
    print("Could not retrieve models:")
    print(error)
