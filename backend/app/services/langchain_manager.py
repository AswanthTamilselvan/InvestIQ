
import os

from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama


class LangChainManager:
    """
    Manages LangChain chat models.

    Supported providers:
    - Gemini
    - Ollama
    """

    def __init__(self):

        load_dotenv()

        self.provider_name = os.getenv(
            "AI_PROVIDER",
            "gemini"
        ).strip().lower()

        self.model = None

        try:

            if self.provider_name == "gemini":

                api_key = os.getenv("GEMINI_API_KEY")
                model_name = os.getenv("GEMINI_MODEL")

                if not api_key:
                    raise ValueError(
                        "GEMINI_API_KEY is missing from .env"
                    )

                if not model_name:
                    raise ValueError(
                        "GEMINI_MODEL is missing from .env"
                    )

                self.model = ChatGoogleGenerativeAI(
                    model=model_name,
                    google_api_key=api_key,
                    temperature=0.2
                )

            elif self.provider_name == "ollama":

                model_name = os.getenv("OLLAMA_MODEL")

                if not model_name:
                    raise ValueError(
                        "OLLAMA_MODEL is missing from .env"
                    )

                self.model = ChatOllama(
                    model=model_name,
                    temperature=0.2
                )

            else:

                raise ValueError(
                    f"Unsupported AI provider: {self.provider_name}"
                )

        except ValueError:
            raise

        except Exception as error:

            raise RuntimeError(
                f"LangChain initialization failed: {error}"
            ) from error

    def generate_response(self, prompt):
        """
        Generate a response using the selected LangChain model.
        """

        if not isinstance(prompt, str) or not prompt.strip():

            raise ValueError(
                "Prompt cannot be empty."
            )

        if self.model is None:

            raise RuntimeError(
                "LangChain model has not been initialized."
            )

        try:

            response = self.model.invoke(prompt)

            content = response.content

            if isinstance(content, str):

                result = content

            elif isinstance(content, list):

                result = "\n".join(
                    str(item.get("text", item))
                    if isinstance(item, dict)
                    else str(item)
                    for item in content
                )

            else:

                raise RuntimeError(
                    "LangChain returned an unsupported response format."
                )

            if not result.strip():

                raise RuntimeError(
                    "LangChain returned an empty response."
                )

            return result.strip()

        except Exception as error:

            raise RuntimeError(
                f"LangChain response generation failed "
                f"using {self.provider_name}: {error}"
            ) from error
