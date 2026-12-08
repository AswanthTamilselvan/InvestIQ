
import yfinance as yf


def inspect_company(symbol):
    print(f"\n========== {symbol} ==========")

    stock = yf.Ticker(symbol)
    info = stock.info

    print("Company:", info.get("longName"))
    print("Trading Currency:", info.get("currency"))
    print("Financial Reporting Currency:", info.get("financialCurrency"))

    statement = stock.financials

    print("\nRaw Revenue:")
    if "Total Revenue" in statement.index:
        print(statement.loc["Total Revenue"].to_dict())
    else:
        print("Revenue not available")


if __name__ == "__main__":
    inspect_company("INFY.NS")
    inspect_company("TCS.NS")
