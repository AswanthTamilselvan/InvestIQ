
import yfinance as yf


def get_stock_info(symbol):
    """
    Retrieve basic financial information for an Indian stock.

    Separately retrieves:
    - Trading currency
    - Financial statement reporting currency
    """

    try:

        if not isinstance(symbol, str) or not symbol.strip():
            return {
                "success": False,
                "message": "A valid stock symbol is required."
            }

        symbol = symbol.strip().upper()

        stock = yf.Ticker(symbol)

        info = stock.info

        if not isinstance(info, dict) or not info:
            return {
                "success": False,
                "message": "No financial information found."
            }

        # Trading and company information.

        company_name = info.get("longName")
        returned_symbol = info.get("symbol")
        currency = info.get("currency")

        # Financial statement reporting currency.

        financial_currency = info.get("financialCurrency")

        if not company_name or not returned_symbol or not currency:
            return {
                "success": False,
                "message": (
                    f"Invalid or unavailable stock symbol: {symbol}. "
                    "Yahoo Finance did not return complete company information."
                )
            }

        financial_data = {

            "company_name": company_name,

            "symbol": returned_symbol,

            # Currency in which the stock trades.

            "currency": currency,

            # Currency used in financial statements.

            "financial_currency": financial_currency,

            "sector": info.get("sector"),

            "industry": info.get("industry"),

            "current_price": info.get("currentPrice"),

            "market_cap": info.get("marketCap"),

            "pe_ratio": info.get("trailingPE"),

            "eps": info.get("trailingEps"),

            "book_value": info.get("bookValue"),

            "dividend_yield": info.get("dividendYield")
        }

        return {
            "success": True,
            "data": financial_data
        }

    except Exception as error:

        return {
            "success": False,
            "message": str(error)
        }
