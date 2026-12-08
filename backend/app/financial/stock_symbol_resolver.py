
import csv
import io
import json
import re
import time

from pathlib import Path

import requests


class StockSymbolResolver:
    """
    NSE official equity database resolver.

    Features:
    - NSE main-board equity securities
    - NSE SME equity securities
    - Local database caching
    - Exact company-name matching
    - Stock-symbol matching
    - Current and legacy company aliases
    - Tata Motors listing disambiguation
    """

    NSE_SOURCES = {
        "MAIN": (
            "https://nsearchives.nseindia.com/"
            "content/equities/EQUITY_L.csv"
        ),
        "SME": (
            "https://nsearchives.nseindia.com/"
            "emerge/corporates/content/SME_EQUITY_L.csv"
        )
    }

    ALLOWED_SERIES = {
        "EQ", "BE", "BZ", "SM", "ST", "SZ"
    }

    CACHE_HOURS = 24

    def __init__(self):

        project_root = Path(__file__).resolve().parents[3]

        self.cache_directory = (
            project_root
            / "backend"
            / "data"
            / "stock_universe"
        )

        self.cache_file = (
            self.cache_directory
            / "nse_equities.json"
        )

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
            ),
            "Accept": "text/csv,*/*"
        })

        self.companies = []

        # Alias values point to current official NSE symbols.
        # Legacy symbols are supported as aliases.

        self.aliases = {
            "ltimindtree": "LTM",
            "lti mindtree": "LTM",
            "ltim": "LTM",
            "ltm limited": "LTM",

            "ongc": "ONGC",

            "nestle india": "NESTLEIND",
            "nestle": "NESTLEIND",

            "dr reddys laboratories": "DRREDDY",
            "dr reddys": "DRREDDY",
            "dr reddy": "DRREDDY",

            "irctc": "IRCTC",

            "dmart": "DMART",
            "avenue supermarts": "DMART",

            "hal": "HAL",
            "hindustan aeronautics": "HAL",

            "irfc": "IRFC",

            "pfc": "PFC",
            "power finance corporation": "PFC",

            "cdsl": "CDSL",
            "central depository services": "CDSL",

            "cams": "CAMS",
            "computer age management services": "CAMS",

            "siemens india": "SIEMENS",

            "mahindra and mahindra": "M&M",
            "m&m": "M&M",

            "larsen and toubro": "LT",
            "l and t": "LT",

            "zomato": "ETERNAL",
            "eternal": "ETERNAL",

            "paytm": "PAYTM",

            "infosys": "INFY",
            "wipro": "WIPRO",
            "tcs": "TCS",

            # Tata Motors separate listings.
            "tata motors commercial vehicles": "TMCV",
            "tata motors commercial vehicles limited": "TMCV",
            "tml commercial vehicles": "TMCV",
            "tmcv": "TMCV",

            "tata motors passenger vehicles": "TMPV",
            "tata motors passenger vehicles limited": "TMPV",
            "tmpv": "TMPV"
        }

        # Normalize alias keys so punctuation and spaces
        # do not affect alias matching.

        self.normalized_aliases = {
            self.normalize(alias): symbol
            for alias, symbol in self.aliases.items()
        }

    @staticmethod
    def normalize(value):
        """Normalize text for exact comparison."""

        value = str(value or "").lower().strip()

        value = value.replace("&", " and ")

        value = re.sub(
            r"[^a-z0-9]",
            "",
            value
        )

        suffixes = [
            "limited",
            "ltd",
            "corporation",
            "corp",
            "incorporated",
            "inc"
        ]

        changed = True

        while changed:

            changed = False

            for suffix in suffixes:

                if (
                    value.endswith(suffix)
                    and len(value) > len(suffix)
                ):

                    value = value[:-len(suffix)]
                    changed = True

        return value

    @staticmethod
    def normalize_header(value):

        return re.sub(
            r"[^a-z0-9]",
            "",
            str(value).lower()
        )

    def download_csv(self, url):

        response = self.session.get(
            url,
            timeout=40
        )

        response.raise_for_status()

        if not response.content:
            raise ValueError("Downloaded CSV is empty.")

        return response.content.decode(
            "utf-8-sig",
            errors="replace"
        )

    def parse_csv(self, csv_text, board):

        reader = csv.DictReader(
            io.StringIO(csv_text)
        )

        records = []

        for original_row in reader:

            row = {
                self.normalize_header(key): value
                for key, value in original_row.items()
                if key
            }

            symbol = str(
                row.get("symbol", "")
            ).strip().upper()

            company_name = str(
                row.get("nameofcompany", "")
            ).strip()

            series = str(
                row.get("series", "")
            ).strip().upper()

            isin = str(
                row.get("isinnumber", "")
            ).strip()

            if not symbol or not company_name:
                continue

            if series not in self.ALLOWED_SERIES:
                continue

            records.append({
                "symbol": symbol,
                "company_name": company_name,
                "series": series,
                "board": board,
                "isin": isin
            })

        return records

    def read_cache(self):

        if not self.cache_file.exists():
            return None

        try:

            with self.cache_file.open(
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            records = data.get("companies", [])

            if not records:
                return None

            return records

        except Exception:
            return None

    def save_cache(self, records):

        self.cache_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        data = {
            "updated_at": time.time(),
            "companies": records
        }

        temporary_file = self.cache_file.with_suffix(
            ".tmp"
        )

        with temporary_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=2
            )

        temporary_file.replace(
            self.cache_file
        )

    def cache_is_fresh(self):

        if not self.cache_file.exists():
            return False

        try:

            with self.cache_file.open(
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            updated_at = data.get(
                "updated_at",
                0
            )

            age_seconds = time.time() - updated_at

            return age_seconds < (
                self.CACHE_HOURS * 60 * 60
            )

        except Exception:
            return False

    def refresh_database(self):

        print("\nDownloading official NSE equity lists...")

        all_records = []

        for board, url in self.NSE_SOURCES.items():

            print(f"Downloading NSE {board} list...")

            csv_text = self.download_csv(url)

            records = self.parse_csv(
                csv_text,
                board
            )

            if not records:

                raise ValueError(
                    f"NSE {board} list contained no valid equity records."
                )

            print(
                f"Loaded {len(records)} {board} securities."
            )

            all_records.extend(records)

        # Remove duplicate symbols.

        unique_records = {}

        for record in all_records:

            unique_records[record["symbol"]] = record

        records = list(
            unique_records.values()
        )

        if len(records) < 100:

            raise ValueError(
                "NSE database validation failed. "
                "Too few securities were downloaded."
            )

        self.save_cache(records)

        print(
            f"\nNSE database refreshed: {len(records)} securities."
        )

        return records

    def load_database(self, force_refresh=False):

        if (
            not force_refresh
            and self.cache_is_fresh()
        ):

            records = self.read_cache()

            if records:

                self.companies = records

                return records

        try:

            records = self.refresh_database()

            self.companies = records

            return records

        except Exception as error:

            cached_records = self.read_cache()

            if cached_records:

                print(
                    "\nWARNING: NSE download failed. "
                    "Using the previously saved database."
                )

                print("Reason:", error)

                self.companies = cached_records

                return cached_records

            raise RuntimeError(
                f"Could not load NSE company database: {error}"
            ) from error

    def find_by_symbol(self, symbol):

        symbol = symbol.upper().strip()

        for company in self.companies:

            if company["symbol"] == symbol:

                return company

        return None

    def find_tata_motors_listings(self):

        symbols = ["TMCV", "TMPV"]

        companies = []

        for symbol in symbols:

            company = self.find_by_symbol(symbol)

            if company:
                companies.append(company)

        return companies

    def resolve_tata_motors(self, query):

        companies = self.find_tata_motors_listings()

        if not companies:
            return None

        # Generic Tata Motors names must not silently
        # resolve to only the commercial-vehicle listing.

        return self.ambiguous_result(
            companies,
            query
        )

    def resolve(self, query):

        if not isinstance(query, str) or not query.strip():

            return {
                "success": False,
                "message": "Please enter a company name or symbol.",
                "candidates": []
            }

        query = query.strip()

        try:

            if not self.companies:
                self.load_database()

            # Explicit NSE ticker.

            if query.upper().endswith(".NS"):

                symbol = query[:-3].upper()

                company = self.find_by_symbol(symbol)

                if company:

                    return self.success_result(company)

                return {
                    "success": False,
                    "message": (
                        f"NSE symbol '{query}' was not found "
                        "in the official equity database."
                    ),
                    "candidates": []
                }

            # Explicit BSE ticker is not yet verified
            # against the BSE security master.

            if query.upper().endswith(".BO"):

                return {
                    "success": False,
                    "message": (
                        "BSE verification will be available "
                        "after the BSE security database is integrated."
                    ),
                    "candidates": []
                }

            normalized_query = self.normalize(query)

            # Generic Tata Motors query:
            # return both current listings.

            if normalized_query == "tatamotors":

                tata_result = self.resolve_tata_motors(query)

                if tata_result:
                    return tata_result

            # Check aliases using normalized input.

            alias_symbol = self.normalized_aliases.get(
                normalized_query
            )

            if alias_symbol:

                company = self.find_by_symbol(
                    alias_symbol
                )

                if company:

                    return self.success_result(company)

            # Match official ticker exactly.

            symbol_matches = [
                company for company in self.companies
                if company["symbol"].lower() == query.lower()
            ]

            if len(symbol_matches) == 1:

                return self.success_result(
                    symbol_matches[0]
                )

            # Match normalized official company name exactly.

            exact_matches = [
                company for company in self.companies
                if self.normalize(company["company_name"])
                == normalized_query
            ]

            if len(exact_matches) == 1:

                return self.success_result(
                    exact_matches[0]
                )

            if len(exact_matches) > 1:

                return self.ambiguous_result(
                    exact_matches,
                    query
                )

            return {
                "success": False,
                "message": (
                    f"No exact NSE equity match found for '{query}'. "
                    "Try the official company name or ticker symbol."
                ),
                "candidates": []
            }

        except Exception as error:

            return {
                "success": False,
                "message": str(error),
                "candidates": []
            }

    @staticmethod
    def success_result(company):

        return {
            "success": True,
            "symbol": company["symbol"] + ".NS",
            "company_name": company["company_name"],
            "exchange": "NSE",
            "series": company["series"],
            "isin": company["isin"],
            "candidates": []
        }

    @staticmethod
    def ambiguous_result(companies, query):

        candidates = []

        for company in companies:

            candidates.append({
                "symbol": company["symbol"] + ".NS",
                "company_name": company["company_name"],
                "exchange": "NSE",
                "series": company["series"],
                "isin": company["isin"]
            })

        return {
            "success": False,
            "message": (
                f"Multiple NSE companies match '{query}'. "
                "Please choose the correct company."
            ),
            "candidates": candidates
        }
