
import os

from dotenv import load_dotenv
from ollama import chat


class OllamaProvider:
    """
    Handles communication with a locally running Ollama server.
    """

    def __init__(self):

        load_dotenv()

        self.model = os.getenv("OLLAMA_MODEL")

        if not self.model:
            raise ValueError(
                "OLLAMA_MODEL is missing from .env"
            )

    def generate_response(self, prompt):
        """
        Generate a response using the configured Ollama model.
        """

        if not isinstance(prompt, str) or not prompt.strip():

            raise ValueError(
                "Ollama prompt cannot be empty."
            )

        try:

            response = chat(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt.strip()
                    }
                ]
            )

            if response is None:

                raise RuntimeError(
                    "Ollama returned no response."
                )

            generated_text = response.message.content

            if not isinstance(generated_text, str):

                raise RuntimeError(
                    "Ollama returned an invalid response."
                )

            if not generated_text.strip():

                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            return generated_text.strip()

        except Exception as error:

            raise RuntimeError(
                f"Ollama request failed using model "
                f"'{self.model}'. Check whether the Ollama server "
                f"is running and the model is available. Details: {error}"
            ) from error
