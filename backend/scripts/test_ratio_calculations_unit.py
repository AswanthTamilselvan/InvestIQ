
import pandas as pd
import pytest

from backend.app.financial.ratio_calculator import (
    is_valid_number,
    safe_divide,
    get_statement_value,
)

from backend.app.financial.ratio_calculator import (
    is_valid_number,
    safe_divide,
    get_statement_value,
    calculate_financial_ratios
)
# 1. Number validation

@pytest.mark.parametrize(
    "value, expected",
    [
        (100, True),
        (10.5, True),
        (0, True),
        (-50, True),
        (None, False),
        (float("nan"), False),
        (float("inf"), False),
        ("invalid", False),
        (True, False),
    ],
)
def test_is_valid_number(value, expected):
    assert is_valid_number(value) == expected


# 2. Safe division

@pytest.mark.parametrize(
    "numerator, denominator, expected",
    [
        (100, 10, 10.0),
        (50, 2, 25.0),
        (10, 0, None),
        (None, 10, None),
        (10, None, None),
        (float("nan"), 10, None),
        (10, float("inf"), None),
    ],
)
def test_safe_divide(numerator, denominator, expected):
    assert safe_divide(numerator, denominator) == expected


# 3. Financial statement value extraction

def test_get_statement_value():
    statement = pd.DataFrame(
        {
            "2026-03-31": [1000, 200],
            "2025-03-31": [900, 150],
        },
        index=["Total Revenue", "Net Income"],
    )

    assert get_statement_value(
        statement, "Total Revenue", 0
    ) == 1000.0

    assert get_statement_value(
        statement, "Net Income", 0
    ) == 200.0


# 4. Alternative metric names

def test_alternative_metric_names():
    statement = pd.DataFrame(
        {
            "2026-03-31": [500],
        },
        index=["Operating Revenue"],
    )

    result = get_statement_value(
        statement,
        ["Total Revenue", "Operating Revenue"],
    )

    assert result == 500.0


# 5. Missing and empty statements

def test_missing_statement():
    assert get_statement_value(None, "Total Revenue") is None

    empty_statement = pd.DataFrame()

    assert get_statement_value(
        empty_statement, "Total Revenue"
    ) is None


# 6. Missing metric

def test_missing_metric():
    statement = pd.DataFrame(
        {"2026-03-31": [100]},
        index=["Total Revenue"],
    )

    assert get_statement_value(
        statement, "Net Income"
    ) is None


# 7. Invalid statement values

def test_invalid_statement_value():
    statement = pd.DataFrame(
        {"2026-03-31": [float("nan")]},
        index=["Total Revenue"],
    )

    assert get_statement_value(
        statement, "Total Revenue"
    ) is None


from unittest.mock import Mock, patch


# --------------------------------------------------
# Helper for financial ratio tests
# --------------------------------------------------

def make_mock_stock(
    income_data=None,
    balance_data=None,
    info=None
):
    """Create a mock Yahoo Finance stock."""

    stock = Mock()

    stock.financials = pd.DataFrame(
        income_data or {},
        index=list(income_data.keys()) if income_data else []
    )

    stock.balance_sheet = pd.DataFrame(
        balance_data or {},
        index=list(balance_data.keys()) if balance_data else []
    )

    stock.info = info or {}

    return stock


def make_financial_statements():
    """Create realistic sample financial statements."""

    income = pd.DataFrame(
        {
            "2026-03-31": [200, 40, 50],
            "2025-03-31": [100, 20, 30]
        },
        index=[
            "Total Revenue",
            "Net Income",
            "Operating Income"
        ]
    )

    balance = pd.DataFrame(
        {
            "2026-03-31": [150, 500, 100, 75],
            "2025-03-31": [100, 400, 80, 60]
        },
        index=[
            "Stockholders Equity",
            "Total Assets",
            "Current Liabilities",
            "Total Debt"
        ]
    )

    return income, balance


# --------------------------------------------------
# Complete financial ratio calculation
# --------------------------------------------------

@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_financial_ratios_success(mock_ticker):

    income, balance = make_financial_statements()

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = balance

    stock.info = {
        "sector": "Technology",
        "industry": "Software",
        "trailingPE": 15
    }

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("TCS.NS")

    assert result["success"] is True

    data = result["data"]

    assert data["symbol"] == "TCS.NS"
    assert data["company_type"] == "non_bank"

    assert data["revenue_growth"] == pytest.approx(100)
    assert data["net_profit_margin"] == pytest.approx(20)
    assert data["operating_profit_margin"] == pytest.approx(25)

    assert data["roe"] == pytest.approx(32)
    assert data["roce"] == pytest.approx(50 / 360 * 100)

    assert data["debt_to_equity"] == pytest.approx(0.5)
    assert data["pe_ratio"] == 15


# --------------------------------------------------
# Bank-specific calculations
# --------------------------------------------------

@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_financial_ratios_for_bank(mock_ticker):

    income, balance = make_financial_statements()

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = balance

    stock.info = {
        "sector": "Financial Services",
        "industry": "Commercial Banks",
        "trailingPE": 12
    }

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("HDFCBANK.NS")

    assert result["success"] is True

    data = result["data"]

    assert data["company_type"] == "bank"

    assert data["roe"] is not None
    assert data["net_profit_margin"] is not None
    assert data["revenue_growth"] is not None

    assert data["operating_profit_margin"] is None
    assert data["roce"] is None
    assert data["debt_to_equity"] is None

    assert len(data["ratio_notes"]) == 4


# --------------------------------------------------
# Missing financial information
# --------------------------------------------------

@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_with_empty_statements(mock_ticker):

    stock = Mock()
    stock.financials = pd.DataFrame()
    stock.balance_sheet = pd.DataFrame()
    stock.info = {}

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is True

    data = result["data"]

    assert data["revenue_growth"] is None
    assert data["net_profit_margin"] is None
    assert data["operating_profit_margin"] is None
    assert data["roe"] is None
    assert data["roce"] is None
    assert data["debt_to_equity"] is None
    assert data["pe_ratio"] is None


# --------------------------------------------------
# Revenue growth edge cases
# --------------------------------------------------

@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_without_previous_revenue(mock_ticker):

    income = pd.DataFrame(
        {
            "2026-03-31": [200, 40, 50]
        },
        index=[
            "Total Revenue",
            "Net Income",
            "Operating Income"
        ]
    )

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = pd.DataFrame()
    stock.info = {}

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is True
    assert result["data"]["revenue_growth"] is None


@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_with_zero_previous_revenue(mock_ticker):

    income = pd.DataFrame(
        {
            "2026-03-31": [200, 40, 50],
            "2025-03-31": [0, 20, 30]
        },
        index=[
            "Total Revenue",
            "Net Income",
            "Operating Income"
        ]
    )

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = pd.DataFrame()
    stock.info = {}

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is True
    assert result["data"]["revenue_growth"] is None


# --------------------------------------------------
# ROE and ROCE edge cases
# --------------------------------------------------

@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_uses_current_equity_when_previous_missing(
    mock_ticker
):

    income = pd.DataFrame(
        {
            "2026-03-31": [200, 40, 50]
        },
        index=[
            "Total Revenue",
            "Net Income",
            "Operating Income"
        ]
    )

    balance = pd.DataFrame(
        {
            "2026-03-31": [150, 500, 100, 75]
        },
        index=[
            "Stockholders Equity",
            "Total Assets",
            "Current Liabilities",
            "Total Debt"
        ]
    )

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = balance
    stock.info = {}

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is True

    data = result["data"]

    assert data["roe"] == pytest.approx(40 / 150 * 100)
    assert data["roce"] == pytest.approx(50 / 400 * 100)


@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_uses_average_capital_employed(
    mock_ticker
):

    income, balance = make_financial_statements()

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = balance
    stock.info = {}

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is True
    assert result["data"]["roce"] == pytest.approx(
        50 / 360 * 100
    )


# --------------------------------------------------
# Alternative metric names
# --------------------------------------------------

@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_supports_alternative_metric_names(
    mock_ticker
):

    income = pd.DataFrame(
        {
            "2026-03-31": [200, 40]
        },
        index=[
            "Operating Revenue",
            "Net Income Common Stockholders"
        ]
    )

    balance = pd.DataFrame(
        {
            "2026-03-31": [150]
        },
        index=["Total Equity Gross Minority Interest"]
    )

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = balance
    stock.info = {}

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is True

    data = result["data"]

    assert data["net_profit_margin"] == pytest.approx(20)
    assert data["roe"] == pytest.approx(40 / 150 * 100)


# --------------------------------------------------
# P/E ratio validation
# --------------------------------------------------

@pytest.mark.parametrize(
    "pe_value",
    [
        None,
        float("nan"),
        float("inf"),
        "invalid",
        True
    ]
)
@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_rejects_invalid_pe(
    mock_ticker,
    pe_value
):

    stock = Mock()
    stock.financials = pd.DataFrame()
    stock.balance_sheet = pd.DataFrame()
    stock.info = {
        "trailingPE": pe_value
    }

    mock_ticker.return_value = stock

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is True
    assert result["data"]["pe_ratio"] is None


# --------------------------------------------------
# Error handling
# --------------------------------------------------

@patch("backend.app.financial.ratio_calculator.yf.Ticker")
def test_calculate_ratios_handles_yahoo_finance_error(
    mock_ticker
):

    mock_ticker.side_effect = Exception("Connection failed")

    result = calculate_financial_ratios("ABC.NS")

    assert result["success"] is False
    assert "Connection failed" in result["message"]


# --------------------------------------------------
# Additional helper edge cases
# --------------------------------------------------

def test_safe_divide_handles_overflow_result():

    result = safe_divide(1e308, 1e-308)

    assert result is None


def test_get_statement_value_handles_invalid_period():

    statement = pd.DataFrame(
        {
            "2026-03-31": [100]
        },
        index=["Total Revenue"]
    )

    assert get_statement_value(
        statement,
        "Total Revenue",
        5
    ) is None


def test_get_statement_value_handles_invalid_metric_names():

    statement = pd.DataFrame(
        {
            "2026-03-31": [100]
        },
        index=["Total Revenue"]
    )

    assert get_statement_value(
        statement,
        None
    ) is None
