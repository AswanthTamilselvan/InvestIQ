
from backend.app.providers.ollama_provider import OllamaProvider


# Create Ollama provider object
ollama = OllamaProvider()

# Send a question
answer = ollama.generate_response(
    "What is the Indian stock market? Explain in simple words."
)

# Display the answer
print("\n========== INVESTIQ OLLAMA RESPONSE ==========")
print(answer)
