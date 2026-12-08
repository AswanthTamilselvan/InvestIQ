
import json
from unittest.mock import Mock

import pytest

from backend.app.services import chatbot as chatbot_module
from backend.app.services.chatbot import InvestIQChatbot


class FakePrompt:
    """Simple prompt substitute for integration testing."""

    def __init__(self, name):
        self.name = name

    def format(self, **kwargs):
        return (
            f"{self.name} prompt: "
            + json.dumps(kwargs, ensure_ascii=False)
        )


class FakePrompts:
    """Mock prompt collection."""

    def risk_analysis(self):
        return FakePrompt("risk")

    def historical_analysis(self):
        return FakePrompt("historical")

    def ratio_explanation(self):
        return FakePrompt("ratio")


@pytest.fixture
def chatbot_environment(monkeypatch):

    ai_manager = Mock()
    ai_manager.generate_response.return_value = "AI explanation"

    stock_resolver = Mock()
    stock_resolver.load_database.return_value = None

    prompts = FakePrompts()

    monkeypatch.setattr(
        chatbot_module,
        "LangChainManager",
        lambda: ai_manager
    )

    monkeypatch.setattr(
        chatbot_module,
        "StockSymbolResolver",
        lambda: stock_resolver
    )

    monkeypatch.setattr(
        chatbot_module,
        "InvestIQPrompts",
        lambda: prompts
    )

    financial_report = Mock()

    monkeypatch.setattr(
        chatbot_module,
        "generate_financial_report",
        financial_report
    )

    chatbot = InvestIQChatbot()

    return {
        "chatbot": chatbot,
        "ai_manager": ai_manager,
        "stock_resolver": stock_resolver,
        "financial_report": financial_report
    }


def configure_reliance_resolution(stock_resolver):

    def resolve_query(query):

        if "reliance" in query.lower():

            return {
                "success": True,
                "symbol": "RELIANCE.NS",
                "company_name": "Reliance Industries Limited",
                "exchange": "NSE",
                "candidates": []
            }

        return {
            "success": False,
            "message": "No exact NSE equity match found.",
            "candidates": []
        }

    stock_resolver.resolve.side_effect = resolve_query



def test_general_financial_question(chatbot_environment):

    chatbot = chatbot_environment["chatbot"]
    ai_manager = chatbot_environment["ai_manager"]
    stock_resolver = chatbot_environment["stock_resolver"]

    # Explicitly simulate a question that does not contain a company.
    stock_resolver.resolve.side_effect = None

    stock_resolver.resolve.return_value = {
        "success": False,
        "message": "No exact NSE equity match found.",
        "candidates": []
    }

    result = chatbot.chat(
        "What is inflation?"
    )

    assert result == "AI explanation"

    ai_manager.generate_response.assert_called_once()

    prompt = ai_manager.generate_response.call_args[0][0]

    assert "What is inflation?" in prompt

    stock_resolver.resolve.assert_called()


def test_company_research_returns_financial_report(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]
    stock_resolver = chatbot_environment["stock_resolver"]
    financial_report = chatbot_environment["financial_report"]
    ai_manager = chatbot_environment["ai_manager"]

    configure_reliance_resolution(stock_resolver)

    financial_report.return_value = {
        "success": True,
        "report": "Reliance financial research report.",
        "financial_ratios": {
            "roe": "15%"
        }
    }

    result = chatbot.chat(
        "Analyse Reliance"
    )

    assert result == "Reliance financial research report."

    financial_report.assert_called_once_with(
        "RELIANCE.NS"
    )

    ai_manager.generate_response.assert_not_called()


def test_risk_analysis_uses_risk_prompt(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]
    stock_resolver = chatbot_environment["stock_resolver"]
    financial_report = chatbot_environment["financial_report"]
    ai_manager = chatbot_environment["ai_manager"]

    configure_reliance_resolution(stock_resolver)

    financial_report.return_value = {
        "success": True,
        "report": "Reliance financial data.",
        "financial_ratios": {}
    }

    result = chatbot.chat(
        "Explain financial risks of Reliance"
    )

    assert result == "AI explanation"

    prompt = ai_manager.generate_response.call_args[0][0]

    assert "risk prompt" in prompt
    assert "Reliance Industries Limited" in prompt
    assert "Reliance financial data." in prompt


def test_historical_analysis_uses_historical_prompt(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]
    stock_resolver = chatbot_environment["stock_resolver"]
    financial_report = chatbot_environment["financial_report"]
    ai_manager = chatbot_environment["ai_manager"]

    configure_reliance_resolution(stock_resolver)

    financial_report.return_value = {
        "success": True,
        "report": "Reliance historical financial data.",
        "financial_ratios": {}
    }

    result = chatbot.chat(
        "Show historical performance of Reliance"
    )

    assert result == "AI explanation"

    prompt = ai_manager.generate_response.call_args[0][0]

    assert "historical prompt" in prompt
    assert "Reliance historical financial data." in prompt


def test_ratio_analysis_uses_actual_ratio_value(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]
    stock_resolver = chatbot_environment["stock_resolver"]
    financial_report = chatbot_environment["financial_report"]
    ai_manager = chatbot_environment["ai_manager"]

    configure_reliance_resolution(stock_resolver)

    financial_report.return_value = {
        "success": True,
        "report": "Reliance financial report.",
        "financial_ratios": {
            "roe": "15%",
            "roce": "18%"
        }
    }

    result = chatbot.chat(
        "Explain ROE of Reliance"
    )

    assert result == "AI explanation"

    prompt = ai_manager.generate_response.call_args[0][0]

    assert "ratio prompt" in prompt
    assert '"ratio_value": "15%"' in prompt
    assert "Return on Equity (ROE)" in prompt


def test_ambiguous_company_returns_candidates(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]
    stock_resolver = chatbot_environment["stock_resolver"]
    financial_report = chatbot_environment["financial_report"]

    stock_resolver.resolve.side_effect = lambda query: (
        {
            "success": False,
            "message": "Multiple possible matches found.",
            "candidates": [
                {
                    "company_name": "Tata Motors Commercial Vehicles Limited",
                    "symbol": "TMCV.NS"
                },
                {
                    "company_name": "Tata Motors Passenger Vehicles Limited",
                    "symbol": "TMPV.NS"
                }
            ]
        }
        if "tata motors" in query.lower()
        else {
            "success": False,
            "message": "No match.",
            "candidates": []
        }
    )

    result = chatbot.chat(
        "Analyse Tata Motors"
    )

    assert "Please choose one of these companies" in result
    assert "TMCV.NS" in result
    assert "TMPV.NS" in result

    financial_report.assert_not_called()


def test_financial_research_failure_returns_error(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]
    stock_resolver = chatbot_environment["stock_resolver"]
    financial_report = chatbot_environment["financial_report"]

    configure_reliance_resolution(stock_resolver)

    financial_report.return_value = {
        "success": False,
        "message": "Financial data unavailable."
    }

    result = chatbot.chat(
        "Analyse Reliance"
    )

    assert "Could not generate financial research" in result
    assert "Financial data unavailable." in result


def test_empty_financial_report_returns_error(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]
    stock_resolver = chatbot_environment["stock_resolver"]
    financial_report = chatbot_environment["financial_report"]

    configure_reliance_resolution(stock_resolver)

    financial_report.return_value = {
        "success": True,
        "report": "",
        "financial_ratios": {}
    }

    result = chatbot.chat(
        "Analyse Reliance"
    )

    assert result == (
        "The financial research engine returned "
        "an empty report."
    )


@pytest.mark.parametrize(
    "invalid_question",
    [
        "",
        "   ",
        None
    ]
)
def test_invalid_question_returns_validation_message(
    chatbot_environment,
    invalid_question
):

    chatbot = chatbot_environment["chatbot"]

    result = chatbot.chat(invalid_question)

    assert result == "Please enter a question."


def test_chat_catches_unexpected_errors(
    chatbot_environment
):

    chatbot = chatbot_environment["chatbot"]

    chatbot.extract_company = Mock(
        side_effect=RuntimeError("Unexpected test error")
    )

    result = chatbot.chat(
        "What is inflation?"
    )

    assert "InvestIQ encountered an error" in result
    assert "Unexpected test error" in result
