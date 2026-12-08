
import math
import yfinance as yf


def is_valid_number(value):
    """Check whether a value is a valid finite number."""

    # Reject missing values and Boolean values.
    if value is None or isinstance(value, bool):
        return False

    try:
        return math.isfinite(float(value))

    except (TypeError, ValueError, OverflowError):
        return False


def safe_divide(numerator, denominator):
    """Safely divide two financial values."""

    if not is_valid_number(numerator):
        return None

    if not is_valid_number(denominator):
        return None

    numerator = float(numerator)
    denominator = float(denominator)

    if denominator == 0:
        return None

    result = numerator / denominator

    return result if math.isfinite(result) else None


def get_statement_value(statement, metric_names, period=0):
    """
    Retrieve a financial metric from a statement.

    Supports one metric name or a list of alternative names.
    """

    if statement is None or statement.empty:
        return None

    if isinstance(metric_names, str):
        metric_names = [metric_names]

    try:
        statement = statement.sort_index(
            axis=1,
            ascending=False
        )

        for metric in metric_names:

            if metric in statement.index:
                value = statement.loc[metric].iloc[period]

                if is_valid_number(value):
                    return float(value)

        return None

    except (IndexError, KeyError, TypeError, ValueError):
        return None


def calculate_financial_ratios(symbol):
    """
    Calculate financial ratios.

    Bank-specific handling:
    - ROE remains available.
    - Net profit margin and revenue growth are calculated,
      but should be interpreted in banking context.
    - Conventional operating profit margin, ROCE and
      debt-to-equity are marked unavailable for banks.
    """

    try:
        stock = yf.Ticker(symbol)

        income = stock.financials
        balance = stock.balance_sheet

        # Retrieve company information.
        info = stock.info

        sector = info.get("sector") or ""
        industry = info.get("industry") or ""

        is_bank = "bank" in industry.lower()

        # --------------------------------------------------
        # 1. Income statement values
        # --------------------------------------------------

        revenue = get_statement_value(
            income,
            ["Total Revenue", "Operating Revenue"],
            0
        )

        previous_revenue = get_statement_value(
            income,
            ["Total Revenue", "Operating Revenue"],
            1
        )

        net_income = get_statement_value(
            income,
            ["Net Income", "Net Income Common Stockholders"],
            0
        )

        operating_income = get_statement_value(
            income,
            ["Operating Income"],
            0
        )

        # --------------------------------------------------
        # 2. Balance sheet values
        # --------------------------------------------------

        equity_names = [
            "Stockholders Equity",
            "Total Stockholder Equity",
            "Total Equity Gross Minority Interest"
        ]

        equity = get_statement_value(
            balance,
            equity_names,
            0
        )

        previous_equity = get_statement_value(
            balance,
            equity_names,
            1
        )

        total_assets = get_statement_value(
            balance,
            ["Total Assets"],
            0
        )

        current_liabilities = get_statement_value(
            balance,
            ["Current Liabilities"],
            0
        )

        total_debt = get_statement_value(
            balance,
            ["Total Debt"],
            0
        )

        # --------------------------------------------------
        # 3. Revenue Growth
        # --------------------------------------------------

        revenue_growth = None

        if (
            revenue is not None
            and previous_revenue is not None
            and previous_revenue > 0
        ):
            revenue_growth = safe_divide(
                revenue - previous_revenue,
                previous_revenue
            )

        # --------------------------------------------------
        # 4. Net Profit Margin
        # --------------------------------------------------

        net_profit_margin = safe_divide(
            net_income,
            revenue
        )

        # --------------------------------------------------
        # 5. Operating Profit Margin
        # --------------------------------------------------

        if is_bank:
            operating_profit_margin = None

        else:
            operating_profit_margin = safe_divide(
                operating_income,
                revenue
            )

        # --------------------------------------------------
        # 6. Return on Equity (ROE)
        # --------------------------------------------------

        average_equity = None

        if equity is not None and previous_equity is not None:
            average_equity = (
                equity + previous_equity
            ) / 2

        elif equity is not None:
            # Use current equity when previous equity
            # is unavailable.
            average_equity = equity

        roe = safe_divide(
            net_income,
            average_equity
        )

        # --------------------------------------------------
        # 7. Return on Capital Employed (ROCE)
        # --------------------------------------------------

        if is_bank:
            roce = None

        else:
            capital_employed = None

            if (
                total_assets is not None
                and current_liabilities is not None
            ):
                current_capital_employed = (
                    total_assets - current_liabilities
                )

                previous_assets = get_statement_value(
                    balance,
                    ["Total Assets"],
                    1
                )

                previous_current_liabilities = get_statement_value(
                    balance,
                    ["Current Liabilities"],
                    1
                )

                if (
                    previous_assets is not None
                    and previous_current_liabilities is not None
                ):
                    previous_capital_employed = (
                        previous_assets
                        - previous_current_liabilities
                    )

                    capital_employed = (
                        current_capital_employed
                        + previous_capital_employed
                    ) / 2

                else:
                    capital_employed = current_capital_employed

            roce = safe_divide(
                operating_income,
                capital_employed
            )

        # --------------------------------------------------
        # 8. Debt-to-Equity
        # --------------------------------------------------

        if is_bank:
            debt_to_equity = None

        else:
            debt_to_equity = safe_divide(
                total_debt,
                equity
            )

        # --------------------------------------------------
        # 9. Price-to-Earnings
        # --------------------------------------------------

        pe_ratio = info.get("trailingPE")

        if not is_valid_number(pe_ratio):
            pe_ratio = None

        else:
            pe_ratio = float(pe_ratio)

        # --------------------------------------------------
        # 10. Prepare results
        # --------------------------------------------------

        ratios = {
            "symbol": symbol,

            "company_type": (
                "bank" if is_bank else "non_bank"
            ),

            "sector": sector,
            "industry": industry,

            "revenue_growth": (
                revenue_growth * 100
                if revenue_growth is not None else None
            ),

            "net_profit_margin": (
                net_profit_margin * 100
                if net_profit_margin is not None else None
            ),

            "operating_profit_margin": (
                operating_profit_margin * 100
                if operating_profit_margin is not None else None
            ),

            "roe": (
                roe * 100
                if roe is not None else None
            ),

            "roce": (
                roce * 100
                if roce is not None else None
            ),

            "debt_to_equity": debt_to_equity,

            "pe_ratio": pe_ratio
        }

        if is_bank:
            ratios["ratio_notes"] = [
                "Conventional operating profit margin is not "
                "calculated for banks.",

                "Conventional ROCE is not calculated for banks.",

                "Conventional debt-to-equity is not calculated "
                "for banks.",

                "Net profit margin and revenue growth require "
                "banking-sector context."
            ]

        return {
            "success": True,
            "data": ratios
        }

    except Exception as error:

        return {
            "success": False,
            "message": str(error)
        }
