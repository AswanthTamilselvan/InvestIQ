
from backend.app.financial.ratio_calculator import (
    calculate_financial_ratios
)


def main():

    symbol = "RELIANCE.NS"

    result = calculate_financial_ratios(symbol)

    print("\n========== INVESTIQ FINANCIAL RATIOS ==========")

    if not result["success"]:
        print("Calculation failed.")
        print(result.get("message", "Unknown error"))
        return

    percentage_metrics = {
        "revenue_growth",
        "net_profit_margin",
        "operating_profit_margin",
        "roe",
        "roce"
    }

    for metric, value in result["data"].items():

        if value is None:
            print(f"{metric}: Data unavailable")

        elif isinstance(value, bool):
            print(f"{metric}: {value}")

        elif isinstance(value, (int, float)):

            if metric in percentage_metrics:
                print(f"{metric}: {value:.2f}%")
            else:
                print(f"{metric}: {value:.2f}")

        elif isinstance(value, list):
            print(f"{metric}:")

            for item in value:
                print(f"  - {item}")

        else:
            print(f"{metric}: {value}")


if __name__ == "__main__":
    main()
