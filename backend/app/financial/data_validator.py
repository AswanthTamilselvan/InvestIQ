
import math


def is_valid_number(value):
    """Return True if a value is a finite number."""
    if value is None:
        return False

    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError, OverflowError):
        return False


def find_metric(statement, possible_names):
    """Find the first matching metric name in a statement."""
    if statement is None or statement.empty:
        return None

    for name in possible_names:
        if name in statement.index:
            return name

    return None


def get_latest_period(statement):
    """Return the latest reporting period in a statement."""
    if statement is None or statement.empty:
        return None

    try:
        return sorted(statement.columns, reverse=True)[0]
    except (TypeError, ValueError):
        return statement.columns[0]


def get_latest_value(statement, metric):
    """Get a metric's value from the latest reporting period."""
    if statement is None or statement.empty or metric is None:
        return None

    period = get_latest_period(statement)

    try:
        return statement.loc[metric, period]
    except (KeyError, TypeError, IndexError):
        return None


def validate_financial_data(symbol):
    """
    Validate financial statements retrieved through yfinance.

    VALID means the implemented checks passed.
    WARNING means some information needs review.
    INVALID means a critical data issue was detected.
    """
    import yfinance as yf

    stock = yf.Ticker(symbol)

    report = {
        "symbol": symbol,
        "overall_status": "VALID",
        "latest_reporting_periods": {},
        "statements": {},
        "checks": [],
        "warnings": [],
        "errors": []
    }

    try:
        statements = {
            "income_statement": stock.financials,
            "balance_sheet": stock.balance_sheet,
            "cash_flow_statement": stock.cashflow
        }
    except Exception as error:
        return {
            "success": False,
            "message": f"Could not retrieve financial statements: {error}"
        }

    # 1. Check statement availability and reporting periods.
    for name, statement in statements.items():
        if statement is None or statement.empty:
            report["statements"][name] = {
                "available": False,
                "reporting_periods": 0,
                "metrics_available": 0
            }

            report["warnings"].append(
                f"{name} is unavailable from the data provider."
            )
            continue

        latest_period = get_latest_period(statement)

        report["statements"][name] = {
            "available": True,
            "reporting_periods": len(statement.columns),
            "metrics_available": len(statement.index)
        }

        report["latest_reporting_periods"][name] = str(latest_period)

    income = statements["income_statement"]
    balance = statements["balance_sheet"]
    cashflow = statements["cash_flow_statement"]

    # 2. Validate income statement.
    if income is not None and not income.empty:
        revenue_name = find_metric(
            income,
            ["Total Revenue", "Operating Revenue"]
        )

        profit_name = find_metric(
            income,
            ["Net Income", "Net Income Common Stockholders"]
        )

        if revenue_name is None:
            report["warnings"].append(
                "Revenue metric was not found in the income statement."
            )
        else:
            revenue = get_latest_value(income, revenue_name)

            if not is_valid_number(revenue):
                report["errors"].append(
                    "Latest revenue is missing or is not a valid finite number."
                )
            elif float(revenue) < 0:
                report["errors"].append(
                    "Latest revenue is negative."
                )
            else:
                report["checks"].append(
                    "Latest revenue is a valid non-negative number."
                )

        if profit_name is None:
            report["warnings"].append(
                "Net income metric was not found in the income statement."
            )
        else:
            profit = get_latest_value(income, profit_name)

            if not is_valid_number(profit):
                report["errors"].append(
                    "Latest net income is missing or is not a valid finite number."
                )
            else:
                report["checks"].append(
                    "Latest net income is a valid finite number."
                )

    # 3. Validate balance sheet.
    if balance is not None and not balance.empty:
        assets_name = find_metric(
            balance,
            ["Total Assets"]
        )

        if assets_name is None:
            report["warnings"].append(
                "Total Assets metric was not found in the balance sheet."
            )
        else:
            assets = get_latest_value(balance, assets_name)

            if not is_valid_number(assets):
                report["errors"].append(
                    "Latest total assets is missing or invalid."
                )
            elif float(assets) < 0:
                report["errors"].append(
                    "Latest total assets is negative."
                )
            else:
                report["checks"].append(
                    "Latest total assets is a valid non-negative number."
                )

        # Use compatible liabilities and equity labels.
        # Prefer total equity including minority interest.
        balance_sheet_pairs = [
            (
                "Total Liabilities Net Minority Interest",
                "Total Equity Gross Minority Interest"
            ),
            (
                "Total Liabilities",
                "Total Stockholder Equity"
            ),
            (
                "Total Liabilities",
                "Stockholders Equity"
            ),
            (
                "Total Liabilities Net Minority Interest",
                "Stockholders Equity"
            )
        ]

        selected_pair = None

        for liabilities_label, equity_label in balance_sheet_pairs:
            if (
                liabilities_label in balance.index
                and equity_label in balance.index
            ):
                selected_pair = (liabilities_label, equity_label)
                break

        if selected_pair is None:
            report["warnings"].append(
                "Could not find a compatible liabilities and equity "
                "metric pair for the balance-sheet consistency check."
            )

        elif assets_name is not None:
            liabilities_name, equity_name = selected_pair

            assets = get_latest_value(balance, assets_name)
            liabilities = get_latest_value(balance, liabilities_name)
            equity = get_latest_value(balance, equity_name)

            if all(
                is_valid_number(value)
                for value in [assets, liabilities, equity]
            ):
                assets = float(assets)
                liabilities = float(liabilities)
                equity = float(equity)

                calculated_total = liabilities + equity
                difference = abs(assets - calculated_total)

                tolerance = max(abs(assets) * 0.01, 1)

                difference_percentage = (
                    difference / abs(assets) * 100
                    if assets != 0
                    else None
                )

                balance_check = {
                    "total_assets": assets,
                    "total_liabilities": liabilities,
                    "total_equity": equity,
                    "liabilities_plus_equity": calculated_total,
                    "difference": difference,
                    "difference_percentage": difference_percentage,
                    "tolerance": tolerance,
                    "liabilities_metric": liabilities_name,
                    "equity_metric": equity_name
                }

                report["balance_sheet_check"] = balance_check

                if difference > tolerance:
                    report["warnings"].append(
                        "Balance sheet totals differ by more than 1%. "
                        "Review the provider's reporting labels and figures."
                    )
                else:
                    report["checks"].append(
                        "Balance sheet totals reconcile within the 1% tolerance."
                    )
            else:
                report["warnings"].append(
                    "Balance sheet reconciliation could not be completed "
                    "because one or more figures are missing or invalid."
                )

    # 4. Check cash flow availability.
    if cashflow is not None and not cashflow.empty:
        report["checks"].append(
            "Cash flow statement is available."
        )

    # 5. Determine overall status.
    if report["errors"]:
        report["overall_status"] = "INVALID"
    elif report["warnings"]:
        report["overall_status"] = "WARNING"

    return {
        "success": True,
        "data": report
    }
