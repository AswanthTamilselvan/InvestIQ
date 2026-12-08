
import pytest

from backend.app.financial.stock_symbol_resolver import (
    StockSymbolResolver
)


@pytest.fixture
def resolver():

    stock_resolver = StockSymbolResolver()

    stock_resolver.companies = [
        {
            "symbol": "RELIANCE",
            "company_name": "Reliance Industries Limited",
            "series": "EQ",
            "board": "MAIN",
            "isin": "INE002A01018"
        },
        {
            "symbol": "TCS",
            "company_name": "Tata Consultancy Services Limited",
            "series": "EQ",
            "board": "MAIN",
            "isin": "INE467B01029"
        },
        {
            "symbol": "LTM",
            "company_name": "LTM Limited",
            "series": "EQ",
            "board": "MAIN",
            "isin": "INE214T01019"
        },
        {
            "symbol": "TMCV",
            "company_name": "Tata Motors Commercial Vehicles Limited",
            "series": "EQ",
            "board": "MAIN",
            "isin": "INE0V0T01012"
        },
        {
            "symbol": "TMPV",
            "company_name": "Tata Motors Passenger Vehicles Limited",
            "series": "EQ",
            "board": "MAIN",
            "isin": "INE0V0U01012"
        }
    ]

    return stock_resolver


def test_resolve_company_name(resolver):

    result = resolver.resolve("Reliance Industries")

    assert result["success"] is True
    assert result["symbol"] == "RELIANCE.NS"
    assert result["exchange"] == "NSE"


def test_resolve_direct_nse_symbol(resolver):

    result = resolver.resolve("TCS")

    assert result["success"] is True
    assert result["symbol"] == "TCS.NS"


def test_resolve_explicit_nse_symbol(resolver):

    result = resolver.resolve("RELIANCE.NS")

    assert result["success"] is True
    assert result["symbol"] == "RELIANCE.NS"


def test_resolve_legacy_company_alias(resolver):

    result = resolver.resolve("LTIMindtree")

    assert result["success"] is True
    assert result["symbol"] == "LTM.NS"


def test_resolve_company_name_with_suffix(resolver):

    result = resolver.resolve(
        "Reliance Industries Limited"
    )

    assert result["success"] is True
    assert result["symbol"] == "RELIANCE.NS"


def test_generic_tata_motors_returns_multiple_candidates(resolver):

    result = resolver.resolve("Tata Motors")

    assert result["success"] is False

    assert len(result["candidates"]) == 2

    candidate_symbols = {
        candidate["symbol"]
        for candidate in result["candidates"]
    }

    assert candidate_symbols == {
        "TMCV.NS",
        "TMPV.NS"
    }


def test_specific_tata_motors_listing(resolver):

    result = resolver.resolve(
        "Tata Motors Commercial Vehicles"
    )

    assert result["success"] is True
    assert result["symbol"] == "TMCV.NS"


def test_invalid_company_name(resolver):

    result = resolver.resolve("Unknown Company XYZ")

    assert result["success"] is False
    assert result["candidates"] == []
    assert "No exact NSE equity match found" in result["message"]


def test_invalid_nse_symbol(resolver):

    result = resolver.resolve("INVALID.NS")

    assert result["success"] is False
    assert result["candidates"] == []
    assert "was not found" in result["message"]


def test_bse_symbol_not_verified(resolver):

    result = resolver.resolve("RELIANCE.BO")

    assert result["success"] is False
    assert "BSE verification" in result["message"]


@pytest.mark.parametrize(
    "invalid_query",
    [
        "",
        "   ",
        None,
        123
    ]
)
def test_invalid_input(resolver, invalid_query):

    result = resolver.resolve(invalid_query)

    assert result["success"] is False
    assert result["candidates"] == []
    assert "Please enter a company name or symbol" in result["message"]


def test_csv_parsing():

    stock_resolver = StockSymbolResolver()

    csv_data = (
        "SYMBOL,NAME OF COMPANY,SERIES,ISIN NUMBER\n"
        "TESTCO,Test Company Limited,EQ,INE123A01010\n"
        "TESTBE,Test BE Company,BE,INE123A01011\n"
        "TESTXX,Invalid Series Company,XX,INE123A01012\n"
        ",Missing Symbol Company,EQ,INE123A01013\n"
    )

    records = stock_resolver.parse_csv(
        csv_data,
        "MAIN"
    )

    assert len(records) == 2

    assert records[0]["symbol"] == "TESTCO"
    assert records[0]["company_name"] == "Test Company Limited"

    assert records[1]["symbol"] == "TESTBE"
    assert records[1]["series"] == "BE"


def test_cache_save_and_read(tmp_path):

    stock_resolver = StockSymbolResolver()

    stock_resolver.cache_directory = tmp_path

    stock_resolver.cache_file = (
        tmp_path / "nse_equities.json"
    )

    sample_records = [
        {
            "symbol": "RELIANCE",
            "company_name": "Reliance Industries Limited",
            "series": "EQ",
            "board": "MAIN",
            "isin": "INE002A01018"
        }
    ]

    stock_resolver.save_cache(sample_records)

    loaded_records = stock_resolver.read_cache()

    assert loaded_records == sample_records

    assert stock_resolver.cache_is_fresh() is True
