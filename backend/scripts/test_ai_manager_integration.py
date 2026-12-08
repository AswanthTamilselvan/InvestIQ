
import pytest

from backend.app.services import ai_manager


class MockGeminiProvider:

    def generate_response(self, prompt):
        return "Gemini test response"


class MockOllamaProvider:

    def generate_response(self, prompt):
        return "Ollama test response"


def test_gemini_provider_selection(monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "gemini")

    monkeypatch.setattr(
        ai_manager,
        "GeminiProvider",
        MockGeminiProvider
    )

    manager = ai_manager.AIManager()

    assert manager.provider_name == "gemini"

    assert isinstance(
        manager.ai_provider,
        MockGeminiProvider
    )


def test_ollama_provider_selection(monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "ollama")

    monkeypatch.setattr(
        ai_manager,
        "OllamaProvider",
        MockOllamaProvider
    )

    manager = ai_manager.AIManager()

    assert manager.provider_name == "ollama"

    assert isinstance(
        manager.ai_provider,
        MockOllamaProvider
    )


def test_unsupported_provider(monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "unsupported")

    with pytest.raises(
        ValueError,
        match="Unsupported AI provider"
    ):

        ai_manager.AIManager()


def test_provider_initialization_error(monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "gemini")

    def failing_provider():
        raise RuntimeError("Provider initialization failed")

    monkeypatch.setattr(
        ai_manager,
        "GeminiProvider",
        failing_provider
    )

    with pytest.raises(
        RuntimeError,
        match="Failed to initialize gemini provider"
    ):

        ai_manager.AIManager()


@pytest.mark.parametrize(
    "invalid_prompt",
    [
        "",
        "   ",
        None,
        123
    ]
)
def test_empty_or_invalid_prompt(invalid_prompt, monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "gemini")

    monkeypatch.setattr(
        ai_manager,
        "GeminiProvider",
        MockGeminiProvider
    )

    manager = ai_manager.AIManager()

    with pytest.raises(
        ValueError,
        match="AI prompt cannot be empty"
    ):

        manager.generate_response(invalid_prompt)


def test_successful_response_generation(monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "gemini")

    monkeypatch.setattr(
        ai_manager,
        "GeminiProvider",
        MockGeminiProvider
    )

    manager = ai_manager.AIManager()

    response = manager.generate_response(
        "Analyse Example Limited"
    )

    assert response == "Gemini test response"


def test_response_is_stripped(monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "gemini")

    monkeypatch.setattr(
        ai_manager,
        "GeminiProvider",
        MockGeminiProvider
    )

    manager = ai_manager.AIManager()

    manager.ai_provider.generate_response = (
        lambda prompt: "   Test response   "
    )

    response = manager.generate_response("Test prompt")

    assert response == "Test response"


def test_provider_generation_error(monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "gemini")

    monkeypatch.setattr(
        ai_manager,
        "GeminiProvider",
        MockGeminiProvider
    )

    manager = ai_manager.AIManager()

    def failing_response(prompt):
        raise RuntimeError("API connection failed")

    manager.ai_provider.generate_response = failing_response

    with pytest.raises(
        RuntimeError,
        match="AI response generation failed using gemini"
    ):

        manager.generate_response("Test prompt")


@pytest.mark.parametrize(
    "invalid_response",
    [
        None,
        123,
        "",
        "   "
    ]
)
def test_invalid_provider_response(invalid_response, monkeypatch):

    monkeypatch.setenv("AI_PROVIDER", "gemini")

    monkeypatch.setattr(
        ai_manager,
        "GeminiProvider",
        MockGeminiProvider
    )

    manager = ai_manager.AIManager()

    manager.ai_provider.generate_response = (
        lambda prompt: invalid_response
    )

    with pytest.raises(
        RuntimeError,
        match="AI response generation failed using gemini"
    ):

        manager.generate_response("Test prompt")
