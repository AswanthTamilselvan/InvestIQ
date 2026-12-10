
import json
import math
from datetime import date, datetime, timezone

from backend.app.services.ai_manager import AIManager

from backend.app.financial.stock_data import get_stock_info

from backend.app.financial.financial_statements import (
    get_income_statement,
    get_balance_sheet,
    get_cash_flow
)

from backend.app.financial.ratio_calculator import (
    calculate_financial_ratios
)

from backend.app.financial.historical_analyzer import (
    analyze_historical_performance
)

from backend.app.financial.data_validator import (
    validate_financial_data
)

from backend.app.financial.financial_formatter import (
    format_currency_amount,
    format_currency_crore,
    format_currency_lakh_crore,
    format_inr_amount
)


def clean_value(value):
    """Convert financial data into JSON-safe values."""

    if value is None:
        return None

    if hasattr(value, "item"):
        try:
            value = value.item()
        except (ValueError, TypeError):
            pass

    if isinstance(value, dict):
        return {
            str(key): clean_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [clean_value(item) for item in value]

    if isinstance(value, float):
        if not math.isfinite(value):
            return None
        return value

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, (str, int, bool)):
        return value

    return str(value)


def replace_missing_values(value):
    """Replace missing values with readable text."""

    if value is None:
        return "Not Available"

    if isinstance(value, dict):
        return {
            key: replace_missing_values(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            replace_missing_values(item)
            for item in value
        ]

    return value


def format_reporting_period(period):
    """Convert reporting dates into YYYY-MM-DD format."""

    if isinstance(period, datetime):
        return period.date().isoformat()

    if isinstance(period, date):
        return period.isoformat()

    period_text = str(period).strip()

    try:
        parsed_date = datetime.fromisoformat(
            period_text.replace("Z", "+00:00")
        )

        return parsed_date.date().isoformat()

    except (ValueError, TypeError):
        return period_text


def format_percentage(value):
    """Format a percentage value to two decimal places."""

    if value is None:
        return None

    try:
        number = float(value)

        if not math.isfinite(number):
            return None

        return f"{number:.2f}%"

    except (TypeError, ValueError, OverflowError):
        return None


def format_decimal(value):
    """Format a numerical ratio to two decimal places."""

    if value is None:
        return None

    try:
        number = float(value)

        if not math.isfinite(number):
            return None

        return round(number, 2)

    except (TypeError, ValueError, OverflowError):
        return None


def get_latest_statement(statement_result):
    """Extract the latest available reporting period."""

    if not isinstance(statement_result, dict):
        return None

    if not statement_result.get("success"):
        return None

    statement_data = statement_result.get("data")

    if not statement_data:
        return None

    try:
        latest_period = max(statement_data.keys())
        metrics = statement_data[latest_period]

        return {
            "period": format_reporting_period(latest_period),
            "metrics": clean_value(metrics)
        }

    except (TypeError, ValueError, KeyError):
        return None


def check_result(result, module_name):
    """Check whether a financial data module succeeded."""

    if not isinstance(result, dict):
        raise ValueError(
            f"{module_name} returned an unexpected response."
        )

    if not result.get("success"):
        message = result.get("message", "Unknown error")

        raise ValueError(
            f"{module_name} failed: {message}"
        )

    return result.get("data")


def format_company_information(company_data):
    """
    Format company information using its trading currency.
    """

    if not company_data:
        return None

    data = company_data.copy()

    trading_currency = data.get("currency")

    if data.get("current_price") is not None:
        data["current_price"] = format_currency_amount(
            data["current_price"],
            trading_currency
        )

    if data.get("market_cap") is not None:
        data["market_cap"] = format_currency_lakh_crore(
            data["market_cap"],
            trading_currency
        )

    if data.get("eps") is not None:
        data["eps"] = format_currency_amount(
            data["eps"],
            trading_currency
        )

    if data.get("book_value") is not None:
        data["book_value"] = format_currency_amount(
            data["book_value"],
            trading_currency
        )

    if data.get("dividend_yield") is not None:
        data["dividend_yield"] = format_percentage(
            data["dividend_yield"]
        )

    if data.get("pe_ratio") is not None:
        data["pe_ratio"] = format_decimal(
            data["pe_ratio"]
        )

    return data


def format_statement_for_report(statement, currency):
    """
    Format financial statement amounts into crore.
    """

    if not statement:
        return None

    formatted = {
        "period": statement.get("period"),
        "metrics": {}
    }

    excluded_terms = [
        "share",
        "per share",
        "eps",
        "ratio",
        "margin",
        "rate",
        "yield",
        "growth",
        "percentage"
    ]

    net_income_candidates = {}

    def net_income_priority(name):
        normalized = name.lower().strip()

        if normalized == "net income":
            return 0

        if normalized == "net income common stockholders":
            return 1

        return 2

    for name, value in statement.get("metrics", {}).items():

        lower_name = name.lower()

        is_numeric = (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
        )

        is_currency_amount = (
            is_numeric
            and not any(
                term in lower_name
                for term in excluded_terms
            )
        )

        if is_currency_amount:
            formatted_value = format_currency_crore(
                value,
                currency
            )
        else:
            formatted_value = value

        is_net_income_metric = (
            "net income" in lower_name
            and "before tax" not in lower_name
            and "pretax" not in lower_name
            and "pre-tax" not in lower_name
        )

        if is_net_income_metric and is_currency_amount:

            if formatted_value not in net_income_candidates:
                net_income_candidates[formatted_value] = {
                    "name": name,
                    "value": formatted_value,
                    "priority": net_income_priority(name)
                }

            elif (
                net_income_priority(name)
                < net_income_candidates[formatted_value]["priority"]
            ):
                net_income_candidates[formatted_value] = {
                    "name": name,
                    "value": formatted_value,
                    "priority": net_income_priority(name)
                }

        else:
            formatted["metrics"][name] = formatted_value

    for candidate in net_income_candidates.values():
        formatted["metrics"][candidate["name"]] = candidate["value"]

    return formatted


def format_ratio_data(ratios):
    """Format financial ratios for readable presentation."""

    if not ratios:
        return None

    formatted = ratios.copy()

    percentage_fields = [
        "revenue_growth",
        "net_profit_margin",
        "operating_profit_margin",
        "roe",
        "roce"
    ]

    decimal_fields = [
        "debt_to_equity",
        "pe_ratio"
    ]

    for field in percentage_fields:
        if field in formatted:
            formatted[field] = format_percentage(
                formatted[field]
            )

    for field in decimal_fields:
        if field in formatted:
            formatted[field] = format_decimal(
                formatted[field]
            )

    return formatted


def format_historical_data(historical, currency):
    """Format historical amounts using the reporting currency."""

    if not historical:
        return None

    formatted = historical.copy()

    periods = []

    for period in historical.get("historical_periods", []):

        period_data = period.copy()

        if period_data.get("revenue") is not None:
            period_data["revenue"] = format_currency_crore(
                period_data["revenue"],
                currency
            )

        if period_data.get("net_income") is not None:
            period_data["net_income"] = format_currency_crore(
                period_data["net_income"],
                currency
            )

        for field in ["revenue_growth", "profit_growth"]:

            if period_data.get(field) is not None:
                period_data[field] = format_percentage(
                    period_data[field]
                )

        periods.append(period_data)

    formatted["historical_periods"] = periods

    if formatted.get("revenue_cagr") is not None:
        formatted["revenue_cagr"] = format_percentage(
            formatted["revenue_cagr"]
        )

    return formatted


def generate_financial_report(symbol):
    """Generate an AI-powered financial research report."""

    try:

        if not isinstance(symbol, str) or not symbol.strip():
            return {
                "success": False,
                "message": "Please provide a valid stock symbol."
            }

        symbol = symbol.strip().upper()

        print("Collecting financial information...")

        # Step 1: Retrieve basic company information.

        stock_info = get_stock_info(symbol)

        if not isinstance(stock_info, dict):
            return {
                "success": False,
                "symbol": symbol,
                "message": (
                    "Stock information retrieval returned "
                    "an unexpected response."
                )
            }

        if not stock_info.get("success") or not stock_info.get("data"):

            details = stock_info.get(
                "message",
                "Company information is unavailable."
            )

            return {
                "success": False,
                "symbol": symbol,
                "message": (
                    f"Invalid or unavailable stock symbol: {symbol}. "
                    f"Details: {details}"
                )
            }

        company_data = stock_info["data"]

        trading_currency = company_data.get("currency")

        financial_currency = company_data.get(
            "financial_currency"
        )

        # Step 2: Retrieve financial statements.

        income = get_income_statement(symbol)
        balance = get_balance_sheet(symbol)
        cashflow = get_cash_flow(symbol)

        print("Calculating financial ratios...")

        # Step 3: Calculate financial ratios.

        ratios = calculate_financial_ratios(symbol)

        print("Analysing historical performance...")

        # Step 4: Analyse historical performance.

        historical = analyze_historical_performance(symbol)

        print("Validating financial data...")

        # Step 5: Validate financial statements.

        validation = validate_financial_data(symbol)

        ratio_data = check_result(
            ratios,
            "Financial ratio calculation"
        )

        historical_data = check_result(
            historical,
            "Historical analysis"
        )

        validation_report = check_result(
            validation,
            "Financial data validation"
        )

        # Step 6: Prepare formatted financial information.

        financial_data = {

            "company_information": format_company_information(
                company_data
            ),

            "financial_statements": {

                "income_statement": format_statement_for_report(
                    get_latest_statement(income),
                    financial_currency
                ),

                "balance_sheet": format_statement_for_report(
                    get_latest_statement(balance),
                    financial_currency
                ),

                "cash_flow_statement": format_statement_for_report(
                    get_latest_statement(cashflow),
                    financial_currency
                )
            },

            "financial_ratios": format_ratio_data(
                ratio_data
            ),

            "historical_analysis": format_historical_data(
                historical_data,
                financial_currency
            ),

            "data_validation": validation_report,

            "data_source": "Yahoo Finance via yfinance",

            "trading_currency": trading_currency,

            "financial_reporting_currency": financial_currency,

            "data_limitations": [
                "Data may be delayed or incomplete.",
                "Market information is displayed using the trading currency.",
                "Financial statement amounts are displayed in crore using the financial reporting currency when available.",
                "No foreign exchange conversion is performed.",
                "Unavailable values are represented as Not Available, not zero.",
                "Financial reporting currency is obtained from the provider and has not been independently verified.",
                "Figures have not been independently audited by InvestIQ."
            ]
        }

        # Make data JSON-safe.

        financial_data = clean_value(financial_data)

        # Replace missing values.

        financial_data = replace_missing_values(financial_data)

        # Keep structured ratios separately for chatbot access.
        # These are the same formatted values used in the report.

        structured_ratios = financial_data.get(
            "financial_ratios",
            {}
        )

        # Stop if validation detects critical errors.

        if validation_report.get("overall_status") == "INVALID":

            return {
                "success": False,
                "symbol": symbol,
                "message": (
                    "Critical financial data validation errors detected. "
                    "AI interpretation was not generated."
                ),
                "validation": validation_report
            }

        # Step 7: AI interpretation prompt.

        prompt = f"""
You are InvestIQ, an Indian stock market financial research assistant.

Interpret the financial information provided below.

IMPORTANT DATA RULES:

1. Use only the figures supplied in the financial data.
2. Never invent, estimate or assume financial figures.
3. Preserve all preformatted financial values exactly.
4. Do not calculate or modify financial ratios.
5. Trading currency and financial reporting currency are separate.
6. Company market information uses the trading currency.
7. Financial statement amounts use the financial reporting currency.
8. Financial statement amounts are displayed in crore of their
   original reporting currency when that currency is available.
9. Never assume that financial statements are reported in INR
   just because the shares trade in INR.
10. No foreign exchange conversion has been performed.
11. Never compare raw INR and USD amounts directly.
12. Market capitalization is displayed in lakh crore of its
    trading currency.
13. Share price, EPS and book value use the trading currency.
14. Percentage values already include the percentage symbol.
15. "Not Available" means the data is missing or unavailable.
    Never interpret it as zero.
16. Always display missing values as "Not Available".
    Never print null, None, NaN or Infinity.
17. Clearly identify reporting periods.
18. Do not claim that VALID means independently audited.
19. Distinguish provider-reported facts from your interpretations.
20. Explain validation warnings whenever they exist.
21. Do not claim that a stock is undervalued or overvalued
    based only on one financial ratio.
22. Do not provide guaranteed returns or personalised buy/sell advice.
23. Do not change, recalculate or reformat supplied figures.
24. Never expose raw financial statement numbers in the report.
25. Never show a raw number alongside a formatted currency value.
26. Never write phrases such as "also reported as", "raw value",
    or "original value" followed by an unformatted financial number.
27. Use the preformatted currency strings supplied in FINANCIAL DATA
    exactly as they appear.
28. Do not add alternative currency representations or duplicate
    financial amounts.
29. If financial reporting currency is Not Available, clearly
    disclose that limitation and do not label raw values as INR.

INTERPRETATION RULES:

1. Do not label debt, profitability, valuation or financial health
   as good, bad, moderate, strong or weak without sufficient
   supporting evidence or a relevant benchmark.
2. Do not infer that a company is financially stable from one
   reporting period or one financial ratio.
3. Explain what a ratio measures before discussing its implications.
4. Clearly separate numerical facts from analytical opinions.
5. If industry comparisons or historical benchmarks are unavailable,
   explicitly say that a definitive comparison cannot be made.
6. Negative cash flows or capital expenditure should be described
   carefully and in context.
7. A successful internal validation check means only that the
   implemented checks passed. It does not independently verify
   the accuracy of the source data.
8. Do not describe financial figures as audited or verified
   unless the supplied information explicitly establishes this.
9. Do not apply conventional non-financial-company debt or cash-flow
   interpretations blindly to banks and other financial institutions.
10. Explain when a financial ratio may not be suitable for a bank.

FINANCIAL DATA:

{json.dumps(financial_data, indent=2, allow_nan=False)}

REPORT FORMAT:

# Company Financial Research Report

## 1. Company Overview

Include company name, sector, industry, trading currency
and available market information.

## 2. Financial Performance

Discuss revenue, operating income, net income and cash flow
where available.

Clearly identify reporting periods and financial reporting currency.

## 3. Financial Ratio Analysis

Explain the supplied ratios and their meaning.

Use the supplied percentage and decimal formatting.
Do not calculate or modify ratio values.

Mention when a conventional ratio may not be appropriate
for the company's sector.

## 4. Historical Performance

Discuss revenue and profit trends using the supplied historical data.

Display missing historical values as "Not Available".

Explain the revenue CAGR using the supplied start and end periods.

## 5. Financial Strengths

Identify positive observations supported by the supplied figures.
Avoid unsupported claims.

## 6. Financial Risks and Weaknesses

Identify potential risks supported by the supplied figures.
Explain limitations and avoid unsupported conclusions.

## 7. Data Quality and Limitations

Mention the data source, trading currency, financial reporting
currency, validation status, missing information, validation
warnings and data limitations.

## 8. Overall Financial Assessment

Provide a balanced summary based only on the available evidence.

Use simple, professional language suitable for an Indian
stock market beginner.

IMPORTANT FORMATTING:

- Never expose raw financial statement numbers.
- Never duplicate a formatted currency amount with its raw value.
- Do not introduce additional numerical representations.
- Each financial amount should appear only in its supplied format.
- Preserve preformatted currency values exactly.
- Do not convert between currencies.
- Do not modify financial ratios or percentages.
- Clearly mention reporting periods in YYYY-MM-DD format.
- Do not interpret missing values as zero.
- Do not invent unavailable financial information.
- Display missing values as "Not Available".
- Never display null, None, NaN or Infinity.
- Preserve "Not Available" exactly as supplied.
"""

        print("Generating AI financial interpretation...")

        # Step 8: Generate the AI report.

        ai_manager = AIManager()

        report = ai_manager.generate_response(prompt)

        if not isinstance(report, str) or not report.strip():

            return {
                "success": False,
                "symbol": symbol,
                "message": (
                    "The AI provider returned an empty or invalid report."
                )
            }

        return {
            "success": True,
            "symbol": symbol,
            "validation_status": validation_report.get(
                "overall_status"
            ),
            "data_source": "Yahoo Finance via yfinance",
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
            "trading_currency": trading_currency,
            "financial_reporting_currency": financial_currency,

            # NEW: Return structured ratios for chatbot access.
            "financial_ratios": structured_ratios,

            "report": report
        }

    except Exception as error:

        return {
            "success": False,
            "symbol": symbol if isinstance(symbol, str) else None,
            "message": str(error)
        }
