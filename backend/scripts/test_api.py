
import pytest

from backend.app.api import create_app

import backend.app.api.research as research_module
import backend.app.api.chat as chat_module


@pytest.fixture
def client():

    app = create_app()
    app.config["TESTING"] = True

    return app.test_client()


# -------------------------------
# HEALTH API TESTS
# -------------------------------

def test_health_endpoint(client):

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["status"] == "healthy"


# -------------------------------
# RESEARCH API TESTS
# -------------------------------

def test_research_success(client, monkeypatch):

    def mock_research(symbol):

        return {
            "success": True,
            "symbol": symbol,
            "report": "Mock financial research report."
        }

    monkeypatch.setattr(
        research_module,
        "generate_financial_report",
        mock_research
    )

    response = client.post(
        "/api/research",
        json={"symbol": "RELIANCE.NS"}
    )

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["symbol"] == "RELIANCE.NS"


def test_research_missing_symbol(client):

    response = client.post(
        "/api/research",
        json={"symbol": ""}
    )

    assert response.status_code == 400
    assert response.json["success"] is False


def test_research_invalid_json(client):

    response = client.post(
        "/api/research",
        data="invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400
    assert response.json["success"] is False


def test_research_engine_failure(client, monkeypatch):

    def mock_research(symbol):

        return {
            "success": False,
            "symbol": symbol,
            "message": "Mock research failure."
        }

    monkeypatch.setattr(
        research_module,
        "generate_financial_report",
        mock_research
    )

    response = client.post(
        "/api/research",
        json={"symbol": "INVALID"}
    )

    assert response.status_code == 422
    assert response.json["success"] is False


# -------------------------------
# CHATBOT API TESTS
# -------------------------------

def test_chat_success(client, monkeypatch):

    class FakeChatbot:

        def chat(self, question, session_id):

            return "Mock chatbot response."

    monkeypatch.setattr(
        chat_module,
        "InvestIQChatbot",
        FakeChatbot
    )

    response = client.post(
        "/api/chat",
        json={
            "question": "What is revenue?",
            "session_id": "test_user_1"
        }
    )

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["session_id"] == "test_user_1"
    assert response.json["response"] == "Mock chatbot response."


def test_chat_missing_question(client):

    response = client.post(
        "/api/chat",
        json={
            "question": "",
            "session_id": "test_user_1"
        }
    )

    assert response.status_code == 400
    assert response.json["success"] is False


def test_chat_invalid_session_id(client):

    response = client.post(
        "/api/chat",
        json={
            "question": "Explain profit.",
            "session_id": ""
        }
    )

    assert response.status_code == 400
    assert response.json["success"] is False


def test_chat_invalid_json(client):

    response = client.post(
        "/api/chat",
        data="invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400
    assert response.json["success"] is False


def test_chatbot_internal_error(client, monkeypatch):

    class FailingChatbot:

        def chat(self, question, session_id):

            raise RuntimeError("Mock chatbot failure.")

    monkeypatch.setattr(
        chat_module,
        "InvestIQChatbot",
        FailingChatbot
    )

    response = client.post(
        "/api/chat",
        json={
            "question": "Explain revenue.",
            "session_id": "test_user_1"
        }
    )

    assert response.status_code == 500
    assert response.json["success"] is False

def test_research_unexpected_exception(client, monkeypatch):

    def mock_research(symbol):

        raise RuntimeError("Mock research engine failure.")

    monkeypatch.setattr(
        research_module,
        "generate_financial_report",
        mock_research
    )

    response = client.post(
        "/api/research",
        json={"symbol": "RELIANCE.NS"}
    )

    assert response.status_code == 500
    assert response.json["success"] is False


def test_research_unexpected_response(client, monkeypatch):

    def mock_research(symbol):

        return "Invalid response"

    monkeypatch.setattr(
        research_module,
        "generate_financial_report",
        mock_research
    )

    response = client.post(
        "/api/research",
        json={"symbol": "RELIANCE.NS"}
    )

    assert response.status_code == 500
    assert response.json["success"] is False
