
import yfinance as yf


def get_income_statement(symbol):
    """Retrieve the company's income statement."""

    stock = yf.Ticker(symbol)
    statement = stock.financials

    if statement.empty:
        return {"success": False, "message": "Income statement unavailable"}

    return {
        "success": True,
        "data": statement.to_dict()
    }


def get_balance_sheet(symbol):
    """Retrieve the company's balance sheet."""

    stock = yf.Ticker(symbol)
    statement = stock.balance_sheet

    if statement.empty:
        return {"success": False, "message": "Balance sheet unavailable"}

    return {
        "success": True,
        "data": statement.to_dict()
    }


def get_cash_flow(symbol):
    """Retrieve the company's cash flow statement."""

    stock = yf.Ticker(symbol)
    statement = stock.cashflow

    if statement.empty:
        return {"success": False, "message": "Cash flow statement unavailable"}

    return {
        "success": True,
        "data": statement.to_dict()
    }
