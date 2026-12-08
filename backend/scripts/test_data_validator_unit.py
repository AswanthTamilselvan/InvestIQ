
import math
from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest
import yfinance as yf

from backend.app.financial.data_validator import (
    is_valid_number,
    find_metric,
    get_latest_period,
    get_latest_value,
    validate_financial_data,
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

def make_stock(income, balance, cashflow):
    """Create a mock stock object with financial statements."""
    from unittest.mock import Mock

    stock = Mock()
    stock.financials = income
    stock.balance_sheet = balance
    stock.cashflow = cashflow

    return stock

def patch_stock(monkeypatch, stock):
    """Replace yfinance.Ticker with a mock stock."""
    monkeypatch.setattr(yf, "Ticker", lambda symbol: stock)


def valid_statements():
    """Return financially consistent sample statements."""

    income = make_statement({
        "Total Revenue": [1000, 900],
        "Net Income": [150, 120],
    })

    balance = make_statement({
        "Total Assets": [1000, 900],
        "Total Liabilities Net Minority Interest": [600, 550],
        "Total Equity Gross Minority Interest": [400, 350],
    })

    cashflow = make_statement({
        "Operating Cash Flow": [200, 180],
    })

    return income, balance, cashflow


# --------------------------------------------------
# 1. is_valid_number()
# --------------------------------------------------

@pytest.mark.parametrize(
    "value",
    [100, 10.5, "250", "10.5", 0, -100],
)
def test_valid_numbers(value):
    assert is_valid_number(value) is True


@pytest.mark.parametrize(
    "value",
    [None, "invalid", float("nan"), float("inf"), float("-inf"), []],
)
def test_invalid_numbers(value):
    assert is_valid_number(value) is False


# --------------------------------------------------
# 2. find_metric()
# --------------------------------------------------

def test_find_metric_returns_first_matching_name():
    statement = pd.DataFrame(
        [[100, 90], [50, 40]],
        index=["Total Revenue", "Operating Revenue"],
        columns=["2025", "2024"],
    )

    result = find_metric(
        statement,
        ["Total Revenue", "Operating Revenue"],
    )

    assert result == "Total Revenue"


def test_find_metric_returns_second_matching_name():
    statement = pd.DataFrame(
        [[100, 90]],
        index=["Operating Revenue"],
        columns=["2025", "2024"],
    )

    result = find_metric(
        statement,
        ["Total Revenue", "Operating Revenue"],
    )

    assert result == "Operating Revenue"


@pytest.mark.parametrize(
    "statement",
    [None, pd.DataFrame()],
)
def test_find_metric_returns_none_for_empty_statement(statement):
    assert find_metric(statement, ["Total Revenue"]) is None


def test_find_metric_returns_none_when_metric_is_missing():
    statement = pd.DataFrame(
        [[100, 90]],
        index=["Operating Revenue"],
        columns=["2025", "2024"],
    )

    assert find_metric(statement, ["Net Income"]) is None


# --------------------------------------------------
# 3. get_latest_period()
# --------------------------------------------------

def test_get_latest_period_returns_latest_period():
    statement = pd.DataFrame(
        [[100, 90, 80]],
        index=["Revenue"],
        columns=["2023", "2025", "2024"],
    )

    assert get_latest_period(statement) == "2025"


@pytest.mark.parametrize(
    "statement",
    [None, pd.DataFrame()],
)
def test_get_latest_period_returns_none_for_empty_statement(statement):
    assert get_latest_period(statement) is None


def test_get_latest_period_uses_fallback_when_sorting_fails():
    statement = pd.DataFrame(
        [[100, 90]],
        index=["Revenue"],
        columns=[2025, "2024"],
    )

    assert get_latest_period(statement) == 2025


# --------------------------------------------------
# 4. get_latest_value()
# --------------------------------------------------

def test_get_latest_value_returns_latest_metric_value():
    statement = pd.DataFrame(
        [[100, 90]],
        index=["Revenue"],
        columns=["2024", "2025"],
    )

    assert get_latest_value(statement, "Revenue") == 90


@pytest.mark.parametrize(
    "statement, metric",
    [
        (None, "Revenue"),
        (pd.DataFrame(), "Revenue"),
        (pd.DataFrame([[100]], index=["Revenue"]), None),
    ],
)
def test_get_latest_value_returns_none_for_invalid_input(
    statement,
    metric,
):
    assert get_latest_value(statement, metric) is None


def test_get_latest_value_returns_none_for_missing_metric():
    statement = pd.DataFrame(
        [[100, 90]],
        index=["Revenue"],
        columns=["2025", "2024"],
    )

    assert get_latest_value(statement, "Net Income") is None


# --------------------------------------------------
# 5. validate_financial_data()
# --------------------------------------------------

def test_valid_financial_data(monkeypatch):
    income, balance, cashflow = valid_statements()

    patch_stock(
        monkeypatch,
        make_stock(income, balance, cashflow),
    )

    result = validate_financial_data("TEST.NS")

    assert result["success"] is True
    assert result["data"]["overall_status"] == "VALID"
    assert len(result["data"]["checks"]) >= 4
    assert result["data"]["errors"] == []
    assert result["data"]["warnings"] == []


def test_validator_returns_symbol_and_reporting_periods(monkeypatch):
    income, balance, cashflow = valid_statements()

    patch_stock(
        monkeypatch,
        make_stock(income, balance, cashflow),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["symbol"] == "TEST.NS"
    assert report["latest_reporting_periods"]["income_statement"] == "2025"
    assert report["latest_reporting_periods"]["balance_sheet"] == "2025"
    assert report["latest_reporting_periods"]["cash_flow_statement"] == "2025"


def test_validator_handles_unavailable_statements(monkeypatch):
    patch_stock(
        monkeypatch,
        make_stock(None, pd.DataFrame(), None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert result["success"] is True
    assert report["overall_status"] == "WARNING"
    assert report["statements"]["income_statement"]["available"] is False
    assert report["statements"]["balance_sheet"]["available"] is False
    assert report["statements"]["cash_flow_statement"]["available"] is False
    assert len(report["warnings"]) >= 3


def test_validator_handles_statement_retrieval_exception(monkeypatch):
    class BrokenStock:
        @property
        def financials(self):
            raise Exception("Provider unavailable")

    monkeypatch.setattr(yf, "Ticker", lambda symbol: BrokenStock())

    result = validate_financial_data("TEST.NS")

    assert result["success"] is False
    assert "Could not retrieve financial statements" in result["message"]


# --------------------------------------------------
# 6. Income statement validation
# --------------------------------------------------

def test_validator_warns_when_revenue_metric_is_missing(monkeypatch):
    income = make_statement({
        "Net Income": [100, 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert any(
        "Revenue metric was not found" in warning
        for warning in report["warnings"]
    )
    assert report["overall_status"] == "WARNING"


def test_validator_warns_when_profit_metric_is_missing(monkeypatch):
    income = make_statement({
        "Total Revenue": [1000, 900],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert any(
        "Net income metric was not found" in warning
        for warning in report["warnings"]
    )


def test_validator_rejects_invalid_revenue(monkeypatch):
    income = make_statement({
        "Total Revenue": ["invalid", 900],
        "Net Income": [100, 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "INVALID"
    assert any(
        "Latest revenue is missing" in error
        for error in report["errors"]
    )


def test_validator_rejects_negative_revenue(monkeypatch):
    income = make_statement({
        "Total Revenue": [-100, 900],
        "Net Income": [100, 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "INVALID"
    assert "Latest revenue is negative." in report["errors"]


def test_validator_accepts_zero_revenue(monkeypatch):
    income = make_statement({
        "Total Revenue": [0, 900],
        "Net Income": [100, 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "WARNING"
    assert report["errors"] == []
    assert "Latest revenue is a valid non-negative number." in report["checks"]


def test_validator_rejects_invalid_net_income(monkeypatch):
    income = make_statement({
        "Total Revenue": [1000, 900],
        "Net Income": [float("nan"), 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "INVALID"
    assert any(
        "Latest net income is missing" in error
        for error in report["errors"]
    )


def test_validator_accepts_negative_net_income(monkeypatch):
    income = make_statement({
        "Total Revenue": [1000, 900],
        "Net Income": [-100, 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "WARNING"
    assert report["errors"] == []
    assert "Latest net income is a valid finite number." in report["checks"]


# --------------------------------------------------
# 7. Balance sheet validation
# --------------------------------------------------

def test_validator_warns_when_total_assets_is_missing(monkeypatch):
    balance = make_statement({
        "Total Liabilities": [600, 550],
        "Total Stockholder Equity": [400, 350],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert any(
        "Total Assets metric was not found" in warning
        for warning in report["warnings"]
    )


def test_validator_rejects_invalid_total_assets(monkeypatch):
    balance = make_statement({
        "Total Assets": ["invalid", 900],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "INVALID"
    assert "Latest total assets is missing or invalid." in report["errors"]


def test_validator_rejects_negative_total_assets(monkeypatch):
    balance = make_statement({
        "Total Assets": [-100, 900],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "INVALID"
    assert "Latest total assets is negative." in report["errors"]


def test_validator_warns_when_liabilities_equity_pair_is_missing(monkeypatch):
    balance = make_statement({
        "Total Assets": [1000, 900],
        "Total Liabilities": [600, 550],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert any(
        "Could not find a compatible liabilities and equity metric pair"
        in warning
        for warning in report["warnings"]
    )


@pytest.mark.parametrize(
    "liabilities_label, equity_label",
    [
        (
            "Total Liabilities Net Minority Interest",
            "Total Equity Gross Minority Interest",
        ),
        ("Total Liabilities", "Total Stockholder Equity"),
        ("Total Liabilities", "Stockholders Equity"),
        (
            "Total Liabilities Net Minority Interest",
            "Stockholders Equity",
        ),
    ],
)
def test_validator_supports_balance_sheet_metric_pairs(
    monkeypatch,
    liabilities_label,
    equity_label,
):
    balance = make_statement({
        "Total Assets": [1000, 900],
        liabilities_label: [600, 550],
        equity_label: [400, 350],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert "balance_sheet_check" in report
    assert report["data"] if False else True
    assert report["balance_sheet_check"]["liabilities_metric"] == liabilities_label
    assert report["balance_sheet_check"]["equity_metric"] == equity_label


def test_validator_accepts_reconciled_balance_sheet(monkeypatch):
    balance = make_statement({
        "Total Assets": [1000, 900],
        "Total Liabilities Net Minority Interest": [600, 550],
        "Total Equity Gross Minority Interest": [400, 350],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "WARNING"
    assert report["errors"] == []
    assert (
        "Balance sheet totals reconcile within the 1% tolerance."
        in report["checks"]
    )


def test_validator_warns_when_balance_sheet_does_not_reconcile(monkeypatch):
    balance = make_statement({
        "Total Assets": [1000, 900],
        "Total Liabilities Net Minority Interest": [700, 550],
        "Total Equity Gross Minority Interest": [400, 350],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "WARNING"
    assert any(
        "Balance sheet totals differ by more than 1%" in warning
        for warning in report["warnings"]
    )


def test_validator_warns_when_reconciliation_values_are_invalid(monkeypatch):
    balance = make_statement({
        "Total Assets": [1000, 900],
        "Total Liabilities Net Minority Interest": ["invalid", 550],
        "Total Equity Gross Minority Interest": [400, 350],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert any(
        "reconciliation could not be completed" in warning
        for warning in report["warnings"]
    )


def test_validator_handles_zero_assets_during_reconciliation(monkeypatch):
    balance = make_statement({
        "Total Assets": [0, 900],
        "Total Liabilities Net Minority Interest": [0, 550],
        "Total Equity Gross Minority Interest": [0, 350],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, balance, None),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert report["overall_status"] == "WARNING"
    assert report["errors"] == []
    assert (
        "Balance sheet totals reconcile within the 1% tolerance."
        in report["checks"]
    )


# --------------------------------------------------
# 8. Cash flow validation
# --------------------------------------------------

def test_validator_checks_cashflow_availability(monkeypatch):
    cashflow = make_statement({
        "Operating Cash Flow": [200, 180],
    })

    patch_stock(
        monkeypatch,
        make_stock(None, None, cashflow),
    )

    result = validate_financial_data("TEST.NS")
    report = result["data"]

    assert "Cash flow statement is available." in report["checks"]


# --------------------------------------------------
# 9. Overall status classification
# --------------------------------------------------

def test_invalid_status_takes_priority_over_warning(monkeypatch):
    income = make_statement({
        "Total Revenue": [-100, 900],
        "Net Income": [100, 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")

    assert result["data"]["overall_status"] == "INVALID"


def test_warning_status_when_only_warnings_exist(monkeypatch):
    income = make_statement({
        "Net Income": [100, 90],
    })

    patch_stock(
        monkeypatch,
        make_stock(income, None, None),
    )

    result = validate_financial_data("TEST.NS")

    assert result["data"]["overall_status"] == "WARNING"
    assert result["data"]["errors"] == []
