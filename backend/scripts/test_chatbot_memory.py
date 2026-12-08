from backend.app.services.chatbot import InvestIQChatbot


def main():

    chatbot = InvestIQChatbot()

    print("\n========== USER 1: INITIAL QUESTION ==========\n")

    response1 = chatbot.chat(
        "Analyze Reliance",
        session_id="user1"
    )

    print(response1)

    print("\n========== USER 1: FOLLOW-UP ==========\n")

    response2 = chatbot.chat(
        "What about its risks?",
        session_id="user1"
    )

    print(response2)

    print("\n========== USER 2: SEPARATE SESSION ==========\n")

    response3 = chatbot.chat(
        "Explain inflation",
        session_id="user2"
    )

    print(response3)

    print("\n========== STORED CONVERSATION HISTORY ==========\n")

    print(chatbot.conversation_memory.get_history("user1"))

    print("\n========== USER 2 HISTORY ==========\n")

    print(chatbot.conversation_memory.get_history("user2"))


if __name__ == "__main__":
    main()