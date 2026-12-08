
from backend.app.providers.gemini_provider import GeminiProvider


# Create Gemini provider object
gemini = GeminiProvider()

# Send a question
answer = gemini.generate_response(
    "What is the Indian stock market? Explain in simple words."
)

# Display the answer
print("\n========== INVESTIQ GEMINI RESPONSE ==========")
print(answer)
