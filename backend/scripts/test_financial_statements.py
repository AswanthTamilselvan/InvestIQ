
import pandas as pd
import pytest
from unittest.mock import Mock, patch

from backend.app.financial.financial_statements import (
    get_income_statement,
    get_balance_sheet,
    get_cash_flow
)


@pytest.fixture
def sample_statement():
    return pd.DataFrame(
        {
            "2025-03-31": [1000, 200],
            "2024-03-31": [800, 150]
        },
        index=["Total Revenue", "Net Income"]
    )


@pytest.mark.parametrize(
    "function_name, attribute, expected_message",
    [
        (
            get_income_statement,
            "financials",
            "Income statement unavailable"
        ),
        (
            get_balance_sheet,
            "balance_sheet",
            "Balance sheet unavailable"
        ),
        (
            get_cash_flow,
            "cashflow",
            "Cash flow statement unavailable"
        )
    ]
)
def test_statement_unavailable(
    function_name,
    attribute,
    expected_message
):
    stock = Mock()
    setattr(stock, attribute, pd.DataFrame())

    with patch(
        "backend.app.financial.financial_statements.yf.Ticker",
        return_value=stock
    ) as mock_ticker:

        result = function_name("RELIANCE.NS")

    mock_ticker.assert_called_once_with("RELIANCE.NS")
    assert result["success"] is False
    assert result["message"] == expected_message


@pytest.mark.parametrize(
    "function_name, attribute",
    [
        (get_income_statement, "financials"),
        (get_balance_sheet, "balance_sheet"),
        (get_cash_flow, "cashflow")
    ]
)
def test_statement_available(
    function_name,
    attribute,
    sample_statement
):
    stock = Mock()
    setattr(stock, attribute, sample_statement)

    with patch(
        "backend.app.financial.financial_statements.yf.Ticker",
        return_value=stock
    ):

        result = function_name("RELIANCE.NS")

    assert result["success"] is True
    assert result["data"] == sample_statement.to_dict()

    for period_data in result["data"].values():
        assert "Total Revenue" in period_data
        assert "Net Income" in period_data
