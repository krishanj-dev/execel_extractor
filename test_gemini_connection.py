
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

try:
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents="Reply with only: Gemini connection successful!"
    )

    print("SUCCESS!")
    print(response.text)

except Exception as error:
    print("Gemini connection failed:")
    print(type(error).__name__)
    print(error)
