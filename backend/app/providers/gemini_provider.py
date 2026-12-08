
import os

from dotenv import load_dotenv
from google import genai


class GeminiProvider:
    """
    Handles communication with Google's Gemini API.
    """

    def __init__(self):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv("GEMINI_MODEL")

        # Validate API configuration
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from .env"
            )

        if not self.model:
            raise ValueError(
                "GEMINI_MODEL is missing from .env"
            )

        try:

            self.client = genai.Client(
                api_key=api_key
            )

        except Exception as error:

            raise RuntimeError(
                f"Failed to initialize Gemini client: {error}"
            ) from error

    def generate_response(self, prompt):
        """
        Generate a response using the configured Gemini model.
        """

        if not isinstance(prompt, str) or not prompt.strip():

            raise ValueError(
                "Gemini prompt cannot be empty."
            )

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            # Check whether Gemini returned a response
            if response is None:

                raise RuntimeError(
                    "Gemini returned no response."
                )

            # Extract generated text
            generated_text = response.text

            if not isinstance(generated_text, str):

                raise RuntimeError(
                    "Gemini returned an invalid response."
                )

            if not generated_text.strip():

                raise RuntimeError(
                    "Gemini returned an empty response. "
                    "The response may have been blocked or contained no text."
                )

            return generated_text.strip()

        except Exception as error:

            raise RuntimeError(
                f"Gemini API request failed using model "
                f"'{self.model}': {error}"
            ) from error
