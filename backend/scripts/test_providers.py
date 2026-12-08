import os

from dotenv import load_dotenv
from google import genai
from ollama import chat


# Load environment variables from the .env file
load_dotenv()


# Read configuration values
gemini_api_key = os.getenv("GEMINI_API_KEY")
gemini_model = os.getenv("GEMINI_MODEL")

ollama_model = os.getenv("OLLAMA_MODEL")

# This is the question we will ask both AI models
question = "Explain the Indian stock market in simple words."


# Test Gemini
print("\n========== GEMINI TEST ==========")

try:
    if not gemini_api_key:
        raise ValueError("Gemini API key is missing from .env")

    client = genai.Client(api_key=gemini_api_key)

    response = client.models.generate_content(
        model=gemini_model,
        contents=question
    )

    print(response.text)

    client.close()

except Exception as error:
    print("Gemini error:", error)


# Test Ollama
print("\n========== OLLAMA TEST ==========")

try:
    response = chat(
        model=ollama_model,
        messages=[
            {
                "role": "user",
                "content": question
            }
        ]
    )

    print(response.message.content)

except Exception as error:
    print("Ollama error:", error)


print("\n========== TEST COMPLETED ==========")