
from backend.app.services.langchain_manager import LangChainManager


def main():

    print("\n========== LANGCHAIN TEST ==========")

    try:

        manager = LangChainManager()

        print(f"Provider: {manager.provider_name}")

        print("\nGenerating AI response...")

        response = manager.generate_response(
            "Explain what financial analysis means "
            "in simple terms in three sentences."
        )

        print("\nAI RESPONSE:")
        print(response)

        print("\nTEST PASSED!")

    except Exception as error:

        print("\nTEST FAILED!")
        print(error)


if __name__ == "__main__":
    main()
