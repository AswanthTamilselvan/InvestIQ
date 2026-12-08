
import math
import yfinance as yf


def get_metric(statement, metric, period):
    """Safely retrieve a finite financial statement value."""

    if statement is None or statement.empty:
        return None

    if metric not in statement.index:
        return None

    try:
        value = statement.loc[metric].iloc[period]

        if value is None:
            return None

        value = float(value)

        if not math.isfinite(value):
            return None

        return value

    except (IndexError, TypeError, ValueError, OverflowError):
        return None


def calculate_growth(current, previous):
    """Calculate percentage growth between two valid values."""

    if current is None or previous is None:
        return None

    if not math.isfinite(current) or not math.isfinite(previous):
        return None

    if previous == 0:
        return None

    return ((current - previous) / abs(previous)) * 100


def calculate_cagr(first_value, last_value, years):
    """Calculate CAGR using positive starting and ending values."""

    if first_value is None or last_value is None:
        return None

    if years is None or years <= 0:
        return None

    if first_value <= 0 or last_value <= 0:
        return None

    try:
        cagr = (
            (last_value / first_value) ** (1 / years) - 1
        ) * 100

        if not math.isfinite(cagr):
            return None

        return cagr

    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def analyze_historical_performance(symbol):
    """Analyse annual revenue, profit and revenue CAGR."""

    try:

        if not isinstance(symbol, str) or not symbol.strip():
            return {
                "success": False,
                "message": "A valid stock symbol is required."
            }

        symbol = symbol.strip().upper()

        stock = yf.Ticker(symbol)

        income = stock.financials

        if income is None or income.empty:
            return {
                "success": False,
                "message": "Historical financial data unavailable."
            }

        # Sort reporting periods from oldest to newest.
        income = income.reindex(
            sorted(income.columns),
            axis=1
        )

        periods = []

        for index, reporting_date in enumerate(income.columns):

            revenue = get_metric(
                income,
                "Total Revenue",
                index
            )

            net_income = get_metric(
                income,
                "Net Income",
                index
            )

            periods.append({
                "period": str(reporting_date.date()),
                "revenue": revenue,
                "net_income": net_income,
                "revenue_growth": None,
                "profit_growth": None
            })

        # Calculate year-over-year growth.
        for index in range(1, len(periods)):

            previous = periods[index - 1]
            current = periods[index]

            current["revenue_growth"] = calculate_growth(
                current["revenue"],
                previous["revenue"]
            )

            current["profit_growth"] = calculate_growth(
                current["net_income"],
                previous["net_income"]
            )

        # Find all reporting periods with valid positive revenue.
        valid_revenue_periods = []

        for index, period in enumerate(periods):

            revenue = period["revenue"]

            if revenue is not None and revenue > 0:
                valid_revenue_periods.append({
                    "index": index,
                    "revenue": revenue,
                    "date": income.columns[index]
                })

        # Calculate CAGR using the earliest and latest
        # reporting periods with valid positive revenue.
        revenue_cagr = None
        cagr_start_period = None
        cagr_end_period = None

        if len(valid_revenue_periods) >= 2:

            first = valid_revenue_periods[0]
            last = valid_revenue_periods[-1]

            years = (
                last["date"] - first["date"]
            ).days / 365.25

            revenue_cagr = calculate_cagr(
                first["revenue"],
                last["revenue"],
                years
            )

            if revenue_cagr is not None:
                cagr_start_period = str(first["date"].date())
                cagr_end_period = str(last["date"].date())

        return {
            "success": True,
            "data": {
                "symbol": symbol,
                "historical_periods": periods,
                "revenue_cagr": revenue_cagr,
                "cagr_start_period": cagr_start_period,
                "cagr_end_period": cagr_end_period
            }
        }

    except Exception as error:

        return {
            "success": False,
            "message": f"Historical analysis failed: {str(error)}"
        }
