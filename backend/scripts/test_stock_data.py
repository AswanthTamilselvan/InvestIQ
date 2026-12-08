
import pytest
from unittest.mock import Mock, patch

from backend.app.financial.stock_data import get_stock_info


@pytest.fixture
def valid_stock_info():
    return {
        "longName": "Reliance Industries Limited",
        "symbol": "RELIANCE.NS",
        "currency": "INR",
        "financialCurrency": "INR",
        "sector": "Energy",
        "industry": "Oil & Gas",
        "currentPrice": 1500.0,
        "marketCap": 1000000000,
        "trailingPE": 25.5,
        "trailingEps": 60.0,
        "bookValue": 500.0,
        "dividendYield": 0.004
    }


def test_get_stock_info_success(valid_stock_info):

    stock = Mock()
    stock.info = valid_stock_info

    with patch(
        "backend.app.financial.stock_data.yf.Ticker",
        return_value=stock
    ) as mock_ticker:

        result = get_stock_info("RELIANCE.NS")

    mock_ticker.assert_called_once_with("RELIANCE.NS")

    assert result["success"] is True

    data = result["data"]

    assert data["company_name"] == "Reliance Industries Limited"
    assert data["symbol"] == "RELIANCE.NS"
    assert data["currency"] == "INR"
    assert data["financial_currency"] == "INR"
    assert data["sector"] == "Energy"
    assert data["industry"] == "Oil & Gas"
    assert data["current_price"] == 1500.0
    assert data["market_cap"] == 1000000000
    assert data["pe_ratio"] == 25.5
    assert data["eps"] == 60.0
    assert data["book_value"] == 500.0
    assert data["dividend_yield"] == 0.004


def test_symbol_is_normalized(valid_stock_info):

    stock = Mock()
    stock.info = valid_stock_info

    with patch(
        "backend.app.financial.stock_data.yf.Ticker",
        return_value=stock
    ) as mock_ticker:

        result = get_stock_info(" reliance.ns ")

    mock_ticker.assert_called_once_with("RELIANCE.NS")
    assert result["success"] is True


@pytest.mark.parametrize(
    "symbol",
    ["", "   ", None, 123, True]
)
def test_invalid_symbol(symbol):

    with patch(
        "backend.app.financial.stock_data.yf.Ticker"
    ) as mock_ticker:

        result = get_stock_info(symbol)

    assert result["success"] is False
    assert result["message"] == "A valid stock symbol is required."

    mock_ticker.assert_not_called()


@pytest.mark.parametrize(
    "info",
    [{}, None, [], "invalid"]
)
def test_no_financial_information(info):

    stock = Mock()
    stock.info = info

    with patch(
        "backend.app.financial.stock_data.yf.Ticker",
        return_value=stock
    ):

        result = get_stock_info("RELIANCE.NS")

    assert result["success"] is False
    assert result["message"] == "No financial information found."


@pytest.mark.parametrize(
    "missing_field",
    ["longName", "symbol", "currency"]
)
def test_missing_required_company_information(
    valid_stock_info,
    missing_field
):

    info = valid_stock_info.copy()
    info[missing_field] = None

    stock = Mock()
    stock.info = info

    with patch(
        "backend.app.financial.stock_data.yf.Ticker",
        return_value=stock
    ):

        result = get_stock_info("RELIANCE.NS")

    assert result["success"] is False
    assert "Invalid or unavailable stock symbol" in result["message"]
    assert "Yahoo Finance did not return complete company information." in result["message"]


def test_missing_optional_fields(valid_stock_info):

    info = {
        "longName": valid_stock_info["longName"],
        "symbol": valid_stock_info["symbol"],
        "currency": valid_stock_info["currency"]
    }

    stock = Mock()
    stock.info = info

    with patch(
        "backend.app.financial.stock_data.yf.Ticker",
        return_value=stock
    ):

        result = get_stock_info("RELIANCE.NS")

    assert result["success"] is True

    data = result["data"]

    assert data["financial_currency"] is None
    assert data["sector"] is None
    assert data["industry"] is None
    assert data["current_price"] is None
    assert data["market_cap"] is None
    assert data["pe_ratio"] is None
    assert data["eps"] is None
    assert data["book_value"] is None
    assert data["dividend_yield"] is None


def test_yahoo_finance_exception():

    with patch(
        "backend.app.financial.stock_data.yf.Ticker",
        side_effect=Exception("Yahoo Finance connection failed")
    ):

        result = get_stock_info("RELIANCE.NS")

    assert result["success"] is False
    assert result["message"] == "Yahoo Finance connection failed"
