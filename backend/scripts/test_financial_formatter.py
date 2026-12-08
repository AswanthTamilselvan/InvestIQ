
import math

from backend.app.financial.financial_formatter import (
    indian_number_format,
    format_inr_amount,
    format_inr_crore,
    format_inr_lakh_crore,
    format_financial_amount,
    format_currency_amount,
    is_valid_number,
)


def test_indian_number_format():
    assert indian_number_format(1057219.50) == "10,57,219.50"
    assert indian_number_format(1000) == "1,000.00"
    assert indian_number_format(100) == "100.00"
    assert indian_number_format(123456789) == "12,34,56,789.00"


def test_negative_number_format():
    assert indian_number_format(-1057219.50) == "-10,57,219.50"


def test_custom_decimal_places():
    assert indian_number_format(1234.567, 2) == "1,234.57"
    assert indian_number_format(1234.567, 0) == "1,234"


def test_invalid_numbers():
    assert indian_number_format(None) == "Not Available"
    assert indian_number_format(float("nan")) == "Not Available"
    assert indian_number_format(float("inf")) == "Not Available"
    assert indian_number_format("invalid") == "Not Available"
    assert indian_number_format(True) == "Not Available"


def test_currency_symbols():
    assert format_inr_amount(1000) == "₹1,000.00"
    assert format_currency_amount(1000, "USD") == "$1,000.00"
    assert format_currency_amount(1000, "GBP") == "£1,000.00"
    assert format_currency_amount(1000, "EUR") == "€1,000.00"


def test_crore_formatting():
    assert format_inr_crore(10000000) == "₹1.00 crore"
    assert format_inr_crore(10572190000000) == "₹10,57,219.00 crore"


def test_lakh_crore_formatting():
    assert format_inr_lakh_crore(1000000000000) == "₹1.00 lakh crore"


def test_original_reporting_currency():
    assert format_financial_amount(10000000, "USD") == "$1.00 crore"
    assert format_financial_amount(10000000, "INR") == "₹1.00 crore"


def test_missing_values():
    assert format_inr_crore(None) == "Not Available"
    assert format_inr_crore(math.nan) == "Not Available"
    assert format_inr_amount(None) == "Not Available"


def test_number_validation():
    assert is_valid_number(100)
    assert is_valid_number(10.5)
    assert not is_valid_number(None)
    assert not is_valid_number(math.nan)
    assert not is_valid_number(math.inf)
    assert not is_valid_number(True)


if __name__ == "__main__":
    print("Running financial formatter unit tests...")
