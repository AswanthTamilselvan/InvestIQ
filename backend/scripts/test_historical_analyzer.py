
import math
from unittest.mock import Mock, patch

import pandas as pd
import pytest

from backend.app.financial.historical_analyzer import (
    get_metric,
    calculate_growth,
    calculate_cagr,
    analyze_historical_performance
)


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def make_statement(data, columns=None):
    """Create a sample financial statement DataFrame."""

    if columns is None:
        columns = ["2025", "2024"]

    return pd.DataFrame.from_dict(
        data,
        orient="index",
        columns=columns
    )


# --------------------------------------------------
# get_metric() tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "value",
    [100, 250.5, 0, -100]
)
def test_get_metric_returns_valid_number(value):
    statement = make_statement(
        {"Total Revenue": [value, 80]}
    )

    assert get_metric(statement, "Total Revenue", 0) == float(value)


@pytest.mark.parametrize(
    "value",
    [None, "invalid", float("nan"), float("inf"), float("-inf")]
)
def test_get_metric_rejects_invalid_values(value):
    statement = make_statement(
        {"Total Revenue": [value, 80]}
    )

    assert get_metric(statement, "Total Revenue", 0) is None


@pytest.mark.parametrize(
    "statement",
    [
        None,
        pd.DataFrame()
    ]
)
def test_get_metric_handles_empty_statement(statement):
    assert get_metric(statement, "Total Revenue", 0) is None


def test_get_metric_handles_missing_metric():
    statement = make_statement(
        {"Net Income": [100, 80]}
    )

    assert get_metric(statement, "Total Revenue", 0) is None


def test_get_metric_handles_invalid_period():
    statement = make_statement(
        {"Total Revenue": [100, 80]}
    )

    assert get_metric(statement, "Total Revenue", 5) is None


def test_get_metric_handles_invalid_period_type():
    statement = make_statement(
        {"Total Revenue": [100, 80]}
    )

    assert get_metric(statement, "Total Revenue", "invalid") is None


# --------------------------------------------------
# calculate_growth() tests
# --------------------------------------------------

def test_calculate_growth_returns_positive_growth():
    assert calculate_growth(120, 100) == 20


def test_calculate_growth_returns_negative_growth():
    assert calculate_growth(80, 100) == -20


def test_calculate_growth_handles_negative_previous_value():
    assert calculate_growth(-50, -100) == 50


@pytest.mark.parametrize(
    "current, previous",
    [
        (None, 100),
        (100, None),
        (float("inf"), 100),
        (100, float("nan")),
        (100, 0)
    ]
)
def test_calculate_growth_handles_invalid_values(current, previous):
    assert calculate_growth(current, previous) is None


# --------------------------------------------------
# calculate_cagr() tests
# --------------------------------------------------

def test_calculate_cagr_returns_valid_result():
    result = calculate_cagr(100, 121, 2)

    assert result == pytest.approx(10)


@pytest.mark.parametrize(
    "first, last, years",
    [
        (None, 100, 2),
        (100, None, 2),
        (100, 200, None),
        (100, 200, 0),
        (100, 200, -1),
        (0, 200, 2),
        (-100, 200, 2),
        (100, 0, 2),
        (100, -200, 2)
    ]
)
def test_calculate_cagr_handles_invalid_inputs(first, last, years):
    assert calculate_cagr(first, last, years) is None


def test_calculate_cagr_handles_overflow():
    assert calculate_cagr(1e-300, 1e300, 1) is None

def test_calculate_cagr_handles_power_overflow():
    result = calculate_cagr(1, 2, 1e-308)

    assert result is None



# --------------------------------------------------
# analyze_historical_performance() tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "symbol",
    [
        None,
        "",
        "   ",
        123
    ]
)
def test_analysis_rejects_invalid_symbol(symbol):
    result = analyze_historical_performance(symbol)

    assert result["success"] is False
    assert result["message"] == "A valid stock symbol is required."


@patch("backend.app.financial.historical_analyzer.yf.Ticker")
def test_analysis_handles_unavailable_financial_data(mock_ticker):
    mock_stock = Mock()
    mock_stock.financials = pd.DataFrame()

    mock_ticker.return_value = mock_stock

    result = analyze_historical_performance("RELIANCE.NS")

    assert result["success"] is False
    assert result["message"] == "Historical financial data unavailable."


@patch("backend.app.financial.historical_analyzer.yf.Ticker")
def test_analysis_returns_historical_performance(mock_ticker):
    dates = pd.to_datetime([
        "2023-03-31",
        "2024-03-31",
        "2025-03-31"
    ])

    income = pd.DataFrame(
        [
            [100, 120, 144],
            [20, 25, 30]
        ],
        index=["Total Revenue", "Net Income"],
        columns=dates
    )

    mock_stock = Mock()
    mock_stock.financials = income
    mock_ticker.return_value = mock_stock

    result = analyze_historical_performance("reliance.ns")

    assert result["success"] is True

    data = result["data"]

    assert data["symbol"] == "RELIANCE.NS"
    assert len(data["historical_periods"]) == 3

    assert data["historical_periods"][1]["revenue_growth"] == pytest.approx(20)
    assert data["historical_periods"][2]["revenue_growth"] == pytest.approx(20)

    assert data["historical_periods"][1]["profit_growth"] == pytest.approx(25)
    assert data["revenue_cagr"] == pytest.approx(20, abs=0.1)

    assert data["cagr_start_period"] == "2023-03-31"
    assert data["cagr_end_period"] == "2025-03-31"


@patch("backend.app.financial.historical_analyzer.yf.Ticker")
def test_analysis_handles_missing_financial_metrics(mock_ticker):
    dates = pd.to_datetime([
        "2024-03-31",
        "2025-03-31"
    ])

    income = pd.DataFrame(
        [
            [100, 120]
        ],
        index=["Total Revenue"],
        columns=dates
    )

    mock_stock = Mock()
    mock_stock.financials = income
    mock_ticker.return_value = mock_stock

    result = analyze_historical_performance("TCS.NS")

    assert result["success"] is True

    periods = result["data"]["historical_periods"]

    assert periods[0]["net_income"] is None
    assert periods[1]["net_income"] is None
    assert periods[1]["profit_growth"] is None


@patch("backend.app.financial.historical_analyzer.yf.Ticker")
def test_analysis_handles_insufficient_revenue_periods(mock_ticker):
    dates = pd.to_datetime([
        "2024-03-31",
        "2025-03-31"
    ])

    income = pd.DataFrame(
        [
            [100, None],
            [20, 25]
        ],
        index=["Total Revenue", "Net Income"],
        columns=dates
    )

    mock_stock = Mock()
    mock_stock.financials = income
    mock_ticker.return_value = mock_stock

    result = analyze_historical_performance("INFY.NS")

    assert result["success"] is True
    assert result["data"]["revenue_cagr"] is None
    assert result["data"]["cagr_start_period"] is None
    assert result["data"]["cagr_end_period"] is None


@patch("backend.app.financial.historical_analyzer.yf.Ticker")
def test_analysis_handles_yahoo_finance_exception(mock_ticker):
    mock_ticker.side_effect = Exception("Connection failed")

    result = analyze_historical_performance("RELIANCE.NS")

    assert result["success"] is False
    assert "Historical analysis failed" in result["message"]
    assert "Connection failed" in result["message"]


@patch("backend.app.financial.historical_analyzer.yf.Ticker")
def test_analysis_sorts_reporting_periods(mock_ticker):
    dates = pd.to_datetime([
        "2025-03-31",
        "2023-03-31",
        "2024-03-31"
    ])

    income = pd.DataFrame(
        [
            [144, 100, 120],
            [30, 20, 25]
        ],
        index=["Total Revenue", "Net Income"],
        columns=dates
    )

    mock_stock = Mock()
    mock_stock.financials = income
    mock_ticker.return_value = mock_stock

    result = analyze_historical_performance("TCS.NS")

    periods = result["data"]["historical_periods"]

    assert periods[0]["period"] == "2023-03-31"
    assert periods[1]["period"] == "2024-03-31"
    assert periods[2]["period"] == "2025-03-31"
