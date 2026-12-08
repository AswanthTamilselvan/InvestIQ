
from backend.app.services.chatbot import InvestIQChatbot


def main():

    print("\n========== INVESTIQ CHATBOT ==========\n")

    try:

        chatbot = InvestIQChatbot()

        print("Chatbot initialized successfully.")

        while True:

            print("\nChoose an option:")
            print("1. General financial question")
            print("2. Company financial analysis")
            print("3. Company financial risks")
            print("4. Company ratio explanation")
            print("5. Historical performance")
            print("0. Exit")

            choice = input("\nEnter your choice: ").strip()

            if choice == "0":
                print("\nExiting InvestIQ chatbot.")
                break

            questions = {
                "1": "Explain compound interest in simple terms.",
                "2": "Analyse Reliance Industries.",
                "3": "What are the financial risks of HDFC Bank?",
                "4": "Explain the ROE ratio of Infosys.",
                "5": "Explain the historical revenue growth of TCS."
            }

            if choice not in questions:

                print("\nInvalid option. Please try again.")
                continue

            question = questions[choice]

            print("\nQuestion:", question)

            print("\nInvestIQ is thinking...\n")

            response = chatbot.chat(question)

            print("\n========== INVESTIQ RESPONSE ==========\n")
            print(response)
            print("\n=======================================\n")

    except Exception as error:

        print("\nCHATBOT TEST FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    main()
