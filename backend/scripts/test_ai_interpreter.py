
import sys

from backend.app.financial.ai_interpreter import (
    generate_financial_report
)


def run_test(symbol):

    print("\n========== INVESTIQ AI RESEARCH ==========")
    print("Testing symbol:", symbol)

    result = generate_financial_report(symbol)

    if not isinstance(result, dict):
        print("\nTEST FAILED!")
        print("Unexpected response from financial report generator.")
        return

    if result.get("success"):

        print("\nTEST PASSED!")
        print("\nCompany:", result.get("symbol"))

        print(
            "Validation Status:",
            result.get("validation_status")
        )

        print("\n========== AI FINANCIAL REPORT ==========\n")

        print(result.get("report", "No report returned."))

    else:

        print("\nREPORT GENERATION FAILED!")
        print("Reason:", result.get("message", "Unknown error"))

        if "validation" in result:

            print("\nValidation Details:")
            print(result["validation"])


if __name__ == "__main__":

    # Use a symbol supplied in the terminal.
    # If no symbol is supplied, test Reliance Industries.

    if len(sys.argv) > 1:
        stock_symbol = sys.argv[1].strip().upper()
    else:
        stock_symbol = "RELIANCE.NS"

    if not stock_symbol:
        print("Please provide a valid stock symbol.")
    else:
        run_test(stock_symbol)
