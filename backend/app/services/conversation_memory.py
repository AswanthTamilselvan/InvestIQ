
class ConversationMemory:
    """
    Stores conversation history separately for each session.
    """

    def __init__(self, max_messages=10):

        if (
            isinstance(max_messages, bool)
            or not isinstance(max_messages, int)
            or max_messages <= 0
        ):
            raise ValueError(
                "max_messages must be a positive integer."
            )

        self.max_messages = max_messages
        self.sessions = {}

    @staticmethod
    def validate_session_id(session_id):

        if (
            not isinstance(session_id, str)
            or not session_id.strip()
        ):
            raise ValueError(
                "Session ID cannot be empty."
            )

        return session_id.strip()

    def get_history(self, session_id="default"):

        session_id = self.validate_session_id(session_id)

        history = self.sessions.get(session_id, [])

        # Return copies so external code cannot modify stored history.
        return [
            message.copy()
            for message in history
        ]

    def add_exchange(
        self,
        session_id,
        user_message,
        assistant_message
    ):
        """
        Store one complete user-assistant exchange.
        """

        session_id = self.validate_session_id(session_id)

        if (
            not isinstance(user_message, str)
            or not user_message.strip()
        ):
            raise ValueError(
                "User message cannot be empty."
            )

        if (
            not isinstance(assistant_message, str)
            or not assistant_message.strip()
        ):
            raise ValueError(
                "Assistant message cannot be empty."
            )

        history = self.sessions.setdefault(
            session_id,
            []
        )

        history.extend([
            {
                "role": "user",
                "content": user_message.strip()
            },
            {
                "role": "assistant",
                "content": assistant_message.strip()
            }
        ])

        # Retain only the most recent messages.
        self.sessions[session_id] = history[
            -self.max_messages:
        ]

    def clear_history(self, session_id="default"):

        session_id = self.validate_session_id(session_id)

        self.sessions.pop(session_id, None)
