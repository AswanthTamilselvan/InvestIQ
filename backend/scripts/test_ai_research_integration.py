from datetime import datetime

import pytest

from backend.app.financial import ai_interpreter

@pytest.fixture
def mock_research_pipeline(monkeypatch):

    calls = {
        "ai_prompt": None
    }

    # Mock stock information.
    monkeypatch.setattr(
        ai_interpreter,
        "get_stock_info",
        lambda symbol: {
            "success": True,
            "data": {
                "company_name": "Example Limited",
                "currency": "INR",
                "financial_currency": "INR",
                "current_price": 100,
                "market_cap": 1000000000,
                "eps": 10,
                "book_value": 50,
                "dividend_yield": 0.02,
                "pe_ratio": 10,
                "sector": "Technology",
                "industry": "Software"
            }
        }
    )

    # Mock financial statements.
    statement_result = {
        "success": True,
        "data": {
            "2025-03-31": {
                "Total Revenue": 1000000000,
                "Net Income": 100000000
            }
        }
    }

    monkeypatch.setattr(
        ai_interpreter,
        "get_income_statement",
        lambda symbol: statement_result
    )

    monkeypatch.setattr(
        ai_interpreter,
        "get_balance_sheet",
        lambda symbol: statement_result
    )

    monkeypatch.setattr(
        ai_interpreter,
        "get_cash_flow",
        lambda symbol: statement_result
    )

    # Mock financial ratios.
    monkeypatch.setattr(
        ai_interpreter,
        "calculate_financial_ratios",
        lambda symbol: {
            "success": True,
            "data": {
                "revenue_growth": 10,
                "net_profit_margin": 10,
                "roe": 15,
                "debt_to_equity": 0.2
            }
        }
    )

    # Mock historical analysis.
    monkeypatch.setattr(
        ai_interpreter,
        "analyze_historical_performance",
        lambda symbol: {
            "success": True,
            "data": {
                "historical_periods": [
                    {
                        "period": "2025-03-31",
                        "revenue": 1000000000,
                        "net_income": 100000000,
                        "revenue_growth": 10,
                        "profit_growth": 12
                    }
                ],
                "revenue_cagr": 10
            }
        }
    )

    # Mock financial data validation.
    monkeypatch.setattr(
        ai_interpreter,
        "validate_financial_data",
        lambda symbol: {
            "success": True,
            "data": {
                "overall_status": "VALID",
                "warnings": []
            }
        }
    )

    # Mock AI provider.
    class MockAIManager:

        def generate_response(self, prompt):

            calls["ai_prompt"] = prompt

            return (
                "# Company Financial Research Report\n\n"
                "Example Limited has successfully completed "
                "the research pipeline."
            )

    monkeypatch.setattr(
        ai_interpreter,
        "AIManager",
        MockAIManager
    )

    return calls


def test_complete_research_pipeline(mock_research_pipeline):

    result = ai_interpreter.generate_financial_report(
        "EXAMPLE.NS"
    )

    assert result["success"] is True

    assert result["symbol"] == "EXAMPLE.NS"

    assert result["validation_status"] == "VALID"

    assert result["data_source"] == "Yahoo Finance via yfinance"

    # Verify report retrieval timestamp.
    assert "retrieved_at_utc" in result

    retrieved_at = datetime.fromisoformat(
        result["retrieved_at_utc"]
    )

    assert retrieved_at.tzinfo is not None
    assert retrieved_at.utcoffset().total_seconds() == 0

    assert result["trading_currency"] == "INR"

    assert result["financial_reporting_currency"] == "INR"

    assert isinstance(result["report"], str)

    assert "Example Limited" in result["report"]

    assert isinstance(result["financial_ratios"], dict)

    # Confirm that the AI prompt was generated.
    prompt = mock_research_pipeline["ai_prompt"]

    assert prompt is not None

    assert "FINANCIAL DATA" in prompt

    assert "Example Limited" in prompt


def test_invalid_stock_symbol_stops_pipeline(monkeypatch):

    monkeypatch.setattr(
        ai_interpreter,
        "get_stock_info",
        lambda symbol: {
            "success": False,
            "message": "Stock symbol not found."
        }
    )

    result = ai_interpreter.generate_financial_report(
        "INVALID.NS"
    )

    assert result["success"] is False

    assert result["symbol"] == "INVALID.NS"

    assert "Invalid or unavailable stock symbol" in result["message"]


def test_invalid_financial_validation_stops_ai_generation(
    mock_research_pipeline,
    monkeypatch
):

    monkeypatch.setattr(
        ai_interpreter,
        "validate_financial_data",
        lambda symbol: {
            "success": True,
            "data": {
                "overall_status": "INVALID",
                "warnings": ["Critical validation error"]
            }
        }
    )

    result = ai_interpreter.generate_financial_report(
        "EXAMPLE.NS"
    )

    assert result["success"] is False

    assert "Critical financial data validation errors" in result["message"]

    # AI must not run when validation status is INVALID.
    assert mock_research_pipeline["ai_prompt"] is None
