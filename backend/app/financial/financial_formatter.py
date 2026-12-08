
import math


CURRENCY_SYMBOLS = {
    "INR": "₹",
    "USD": "$",
    "GBP": "£",
    "EUR": "€",
}


def is_valid_number(value):
    """Check whether a value is a valid finite number."""

    if value is None or isinstance(value, bool):
        return False

    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError, OverflowError):
        return False


def indian_number_format(value, decimals=2):
    """
    Format a number using Indian comma grouping.

    Examples:
    1057219.50 -> 10,57,219.50
    1234.567 with decimals=0 -> 1,234
    """

    if not is_valid_number(value):
        return "Not Available"

    if (
        not isinstance(decimals, int)
        or isinstance(decimals, bool)
        or decimals < 0
    ):
        raise ValueError(
            "Decimal places must be a non-negative integer."
        )

    value = float(value)

    sign = "-" if value < 0 else ""
    value = abs(value)

    if decimals == 0:
        # Truncate the fractional part instead of rounding.
        integer_part = str(int(value))
        decimal_part = ""

    else:
        formatted = f"{value:.{decimals}f}"
        integer_part, decimal_part = formatted.split(".")

    # Apply Indian comma grouping.
    if len(integer_part) > 3:

        last_three = integer_part[-3:]
        remaining = integer_part[:-3]

        groups = []

        while len(remaining) > 2:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]

        if remaining:
            groups.insert(0, remaining)

        integer_part = ",".join(groups + [last_three])

    if decimals == 0:
        return f"{sign}{integer_part}"

    return f"{sign}{integer_part}.{decimal_part}"


def get_currency_label(currency):
    """Return a readable currency symbol or currency code."""

    if not isinstance(currency, str):
        return "Currency not specified"

    currency = currency.strip().upper()

    if not currency:
        return "Currency not specified"

    return CURRENCY_SYMBOLS.get(currency, currency)


def format_currency_amount(value, currency="INR", decimals=2):
    """Format an amount without changing its original currency."""

    if not is_valid_number(value):
        return "Not Available"

    currency_label = get_currency_label(currency)

    return (
        f"{currency_label}"
        f"{indian_number_format(value, decimals)}"
    )


def format_currency_crore(value, currency="INR", decimals=2):
    """
    Convert a financial amount into crore in its original currency.

    1 crore = 10,000,000 units of the same currency.

    No foreign exchange conversion is performed.
    """

    if not is_valid_number(value):
        return "Not Available"

    if not isinstance(currency, str) or not currency.strip():
        return (
            f"{indian_number_format(value, decimals)} "
            "(reporting currency unavailable; raw value)"
        )

    crore_value = float(value) / 10_000_000

    currency_label = get_currency_label(currency)

    return (
        f"{currency_label}"
        f"{indian_number_format(crore_value, decimals)} "
        f"crore"
    )


def format_currency_lakh_crore(
    value,
    currency="INR",
    decimals=2
):
    """
    Convert an amount into lakh crore in its original currency.

    1 lakh crore = 1,000,000,000,000 units of the same currency.
    """

    if not is_valid_number(value):
        return "Not Available"

    if not isinstance(currency, str) or not currency.strip():
        return (
            f"{indian_number_format(value, decimals)} "
            "(currency unavailable; raw value)"
        )

    lakh_crore_value = float(value) / 1_000_000_000_000

    currency_label = get_currency_label(currency)

    return (
        f"{currency_label}"
        f"{indian_number_format(lakh_crore_value, decimals)} "
        f"lakh crore"
    )


# Backward-compatible INR formatting functions.

def format_inr_amount(value, decimals=2):
    """Format an INR amount."""

    return format_currency_amount(
        value,
        currency="INR",
        decimals=decimals
    )


def format_inr_crore(value, decimals=2):
    """Format an INR amount in crore."""

    return format_currency_crore(
        value,
        currency="INR",
        decimals=decimals
    )


def format_inr_lakh_crore(value, decimals=2):
    """Format an INR amount in lakh crore."""

    return format_currency_lakh_crore(
        value,
        currency="INR",
        decimals=decimals
    )


def format_financial_amount(value, currency="INR"):
    """Format a financial amount in its original reporting currency."""

    return format_currency_crore(value, currency)
