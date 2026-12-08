
import os

from dotenv import load_dotenv

from backend.app.providers.gemini_provider import GeminiProvider
from backend.app.providers.ollama_provider import OllamaProvider


class AIManager:
    """
    Manages AI providers and generates responses.

    Supported providers:
    - Gemini
    - Ollama
    """

    def __init__(self):

        load_dotenv()

        provider = os.getenv(
            "AI_PROVIDER",
            "gemini"
        ).strip().lower()

        self.provider_name = provider
        self.ai_provider = None

        try:

            if self.provider_name == "gemini":

                self.ai_provider = GeminiProvider()

            elif self.provider_name == "ollama":

                self.ai_provider = OllamaProvider()

            else:

                raise ValueError(
                    f"Unsupported AI provider: {provider}. "
                    "Supported providers are Gemini and Ollama."
                )

        except ValueError:
            raise

        except Exception as error:

            raise RuntimeError(
                f"Failed to initialize {self.provider_name} provider: "
                f"{error}"
            ) from error

    def generate_response(self, prompt):
        """
        Generate an AI response using the selected provider.
        """

        if not isinstance(prompt, str) or not prompt.strip():

            raise ValueError(
                "The AI prompt cannot be empty."
            )

        if self.ai_provider is None:

            raise RuntimeError(
                "AI provider has not been initialized."
            )

        try:

            response = self.ai_provider.generate_response(
                prompt
            )

            if not isinstance(response, str):

                raise RuntimeError(
                    f"{self.provider_name} returned an invalid response type."
                )

            if not response.strip():

                raise RuntimeError(
                    f"{self.provider_name} returned an empty response."
                )

            return response.strip()

        except Exception as error:

            raise RuntimeError(
                f"AI response generation failed using "
                f"{self.provider_name}: {error}"
            ) from error
