
from backend.app.financial.data_validator import (
    validate_financial_data
)


symbol = "RELIANCE.NS"

result = validate_financial_data(symbol)

print("\n========== INVESTIQ DATA VALIDATION ==========")

if result["success"]:

    report = result["data"]

    print("\nCompany:", report["symbol"])

    print("\nOverall Status:", report["overall_status"])

    print("\n---------- STATEMENT AVAILABILITY ----------")

    for name, details in report["statements"].items():

        print(f"\n{name}")

        for key, value in details.items():
            print(f"{key}: {value}")

    print("\n---------- WARNINGS ----------")

    if report["warnings"]:
        for warning in report["warnings"]:
            print("-", warning)
    else:
        print("No warnings found.")

    print("\n---------- ERRORS ----------")

    if report["errors"]:
        for error in report["errors"]:
            print("-", error)
    else:
        print("No errors found.")

else:
    print("Validation failed.")
