
from backend.app.financial.stock_symbol_resolver import StockSymbolResolver


def main():

    print("\n========== INVESTIQ NSE STOCK RESOLVER ==========")

    resolver = StockSymbolResolver()

    try:

        resolver.load_database()

        print(
            f"\nLoaded {len(resolver.companies)} NSE securities."
        )

    except Exception as error:

        print("\nDATABASE LOAD FAILED!")
        print(error)
        return

    while True:

        query = input(
            "\nEnter company name or symbol "
            "(or 'refresh' / 'exit'): "
        ).strip()

        if query.lower() == "exit":

            print("\nTesting completed.")
            break

        if query.lower() == "refresh":

            try:

                resolver.load_database(
                    force_refresh=True
                )

                print(
                    "\nDatabase refreshed successfully."
                )

            except Exception as error:

                print("\nREFRESH FAILED!")
                print(error)

            continue

        result = resolver.resolve(query)

        if result["success"]:

            print("\nCOMPANY FOUND!")

            print("Company:", result["company_name"])
            print("Symbol:", result["symbol"])
            print("Exchange:", result["exchange"])
            print("Series:", result["series"])
            print("ISIN:", result["isin"])

        else:

            print("\nSEARCH RESULT:")
            print(result["message"])

            for index, candidate in enumerate(
                result.get("candidates", []),
                start=1
            ):

                print(
                    f"{index}. {candidate['company_name']} "
                    f"({candidate['symbol']})"
                )


if __name__ == "__main__":
    main()
