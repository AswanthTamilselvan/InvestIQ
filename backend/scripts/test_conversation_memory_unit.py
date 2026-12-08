
import pytest

from backend.app.services.conversation_memory import (
    ConversationMemory
)


def test_initial_history_is_empty():

    memory = ConversationMemory()

    assert memory.get_history() == []


def test_add_exchange():

    memory = ConversationMemory()

    memory.add_exchange(
        "session_1",
        "Analyse Reliance",
        "Reliance research report."
    )

    history = memory.get_history("session_1")

    assert len(history) == 2

    assert history[0] == {
        "role": "user",
        "content": "Analyse Reliance"
    }

    assert history[1] == {
        "role": "assistant",
        "content": "Reliance research report."
    }


def test_separate_sessions():

    memory = ConversationMemory()

    memory.add_exchange(
        "session_1",
        "Analyse Reliance",
        "Reliance report"
    )

    memory.add_exchange(
        "session_2",
        "Analyse Infosys",
        "Infosys report"
    )

    assert "Reliance" in memory.get_history("session_1")[0]["content"]

    assert "Infosys" in memory.get_history("session_2")[0]["content"]


def test_history_limit():

    memory = ConversationMemory(max_messages=4)

    for index in range(3):

        memory.add_exchange(
            "session_1",
            f"Question {index}",
            f"Answer {index}"
        )

    history = memory.get_history("session_1")

    assert len(history) == 4
    assert history[0]["content"] == "Question 1"
    assert history[-1]["content"] == "Answer 2"


def test_clear_history():

    memory = ConversationMemory()

    memory.add_exchange(
        "session_1",
        "Hello",
        "Hi"
    )

    memory.clear_history("session_1")

    assert memory.get_history("session_1") == []


def test_clearing_one_session_preserves_another():

    memory = ConversationMemory()

    memory.add_exchange("session_1", "Hello", "Hi")
    memory.add_exchange("session_2", "Hello", "Hi")

    memory.clear_history("session_1")

    assert memory.get_history("session_1") == []
    assert len(memory.get_history("session_2")) == 2


def test_invalid_max_messages():

    with pytest.raises(ValueError):
        ConversationMemory(max_messages=0)


def test_invalid_session_id():

    memory = ConversationMemory()

    with pytest.raises(ValueError):
        memory.get_history("")


def test_empty_user_message():

    memory = ConversationMemory()

    with pytest.raises(ValueError):
        memory.add_exchange("session_1", "", "Answer")


def test_empty_assistant_message():

    memory = ConversationMemory()

    with pytest.raises(ValueError):
        memory.add_exchange("session_1", "Question", "")


def test_history_returns_copies():

    memory = ConversationMemory()

    memory.add_exchange(
        "session_1",
        "Hello",
        "Hi"
    )

    history = memory.get_history("session_1")

    history[0]["content"] = "Modified"

    assert (
        memory.get_history("session_1")[0]["content"]
        == "Hello"
    )
