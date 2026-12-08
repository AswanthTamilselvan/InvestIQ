
import pytest

from backend.app.financial.financial_formatter import (
    is_valid_number,
    indian_number_format,
    get_currency_label,
    format_currency_amount,
    format_currency_crore,
    format_currency_lakh_crore,
    format_inr_amount,
    format_inr_crore,
    format_inr_lakh_crore,
    format_financial_amount,
)


# --------------------------------------------------
# 1. Number validation tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "value, expected",
    [
        (100, True),
        (100.50, True),
        ("123.45", True),
        (0, True),
        (-500, True),
        (None, False),
        (True, False),
        (False, False),
        ("invalid", False),
        (float("nan"), False),
        (float("inf"), False),
        (float("-inf"), False),
    ]
)
def test_is_valid_number(value, expected):
    assert is_valid_number(value) == expected


# --------------------------------------------------
# 2. Indian number formatting tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "value, expected",
    [
        (100, "100.00"),
        (1234, "1,234.00"),
        (123456, "1,23,456.00"),
        (1234567.89, "12,34,567.89"),
        (1057219.50, "10,57,219.50"),
        (-1234567.89, "-12,34,567.89"),
        (0, "0.00"),
    ]
)
def test_indian_number_format(value, expected):
    assert indian_number_format(value) == expected


def test_indian_number_format_invalid_value():
    assert indian_number_format(None) == "Not Available"


# --------------------------------------------------
# 3. Currency label tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "currency, expected",
    [
        ("INR", "\u20b9"),
        ("USD", "$"),
        ("GBP", "\u00a3"),
        ("EUR", "\u20ac"),
        ("JPY", "JPY"),
        ("inr", "\u20b9"),
        (" INR ", "\u20b9"),
        ("", "Currency not specified"),
        (None, "Currency not specified"),
    ]
)
def test_get_currency_label(currency, expected):
    assert get_currency_label(currency) == expected


# --------------------------------------------------
# 4. Currency amount formatting tests
# --------------------------------------------------

def test_format_currency_amount_inr():
    assert format_currency_amount(
        1057219.50,
        "INR"
    ) == "\u20b910,57,219.50"


def test_format_currency_amount_usd():
    assert format_currency_amount(
        1000000,
        "USD"
    ) == "$10,00,000.00"


def test_format_currency_amount_invalid_value():
    assert format_currency_amount(
        None,
        "INR"
    ) == "Not Available"


# --------------------------------------------------
# 5. Crore formatting tests
# --------------------------------------------------

def test_format_currency_crore():
    assert format_currency_crore(
        125000000,
        "INR"
    ) == "\u20b912.50 crore"


def test_format_currency_crore_usd():
    assert format_currency_crore(
        250000000,
        "USD"
    ) == "$25.00 crore"


def test_format_currency_crore_invalid_value():
    assert format_currency_crore(
        None,
        "INR"
    ) == "Not Available"


def test_format_currency_crore_without_currency():
    assert format_currency_crore(
        125000000,
        None
    ) == "12,50,00,000.00 (reporting currency unavailable; raw value)"


# --------------------------------------------------
# 6. Lakh crore formatting tests
# --------------------------------------------------

def test_format_currency_lakh_crore():
    assert format_currency_lakh_crore(
        1500000000000,
        "INR"
    ) == "\u20b91.50 lakh crore"


def test_format_currency_lakh_crore_invalid_value():
    assert format_currency_lakh_crore(
        None,
        "INR"
    ) == "Not Available"


def test_format_currency_lakh_crore_without_currency():
    assert format_currency_lakh_crore(
        1500000000000,
        None
    ) == "15,00,00,00,00,000.00 (currency unavailable; raw value)"


# --------------------------------------------------
# 7. Backward-compatible INR functions
# --------------------------------------------------

def test_format_inr_amount():
    assert format_inr_amount(
        1057219.50
    ) == "\u20b910,57,219.50"


def test_format_inr_crore():
    assert format_inr_crore(
        125000000
    ) == "\u20b912.50 crore"


def test_format_inr_lakh_crore():
    assert format_inr_lakh_crore(
        1500000000000
    ) == "\u20b91.50 lakh crore"


# --------------------------------------------------
# 8. Financial amount formatting
# --------------------------------------------------

def test_format_financial_amount():
    assert format_financial_amount(
        125000000,
        "INR"
    ) == "\u20b912.50 crore"


def test_format_financial_amount_usd():
    assert format_financial_amount(
        250000000,
        "USD"
    ) == "$25.00 crore"
