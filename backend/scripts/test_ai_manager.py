
from backend.app.services.ai_manager import AIManager


ai = AIManager()

answer = ai.generate_response(
    "Explain market capitalisation in simple words."
)

print("\n========== INVESTIQ AI MANAGER ==========")
print("Selected provider:", ai.provider_name)
print(answer)
