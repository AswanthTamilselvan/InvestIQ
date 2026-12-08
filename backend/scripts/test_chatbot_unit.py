
import pytest

from backend.app.services.chatbot import InvestIQChatbot


# --------------------------------------------------
# Fake stock resolver for isolated unit testing
# --------------------------------------------------

class FakeStockResolver:

    def __init__(self, responses=None):
        self.responses = responses or {}
        self.calls = []

    def resolve(self, phrase):
        self.calls.append(phrase)

        return self.responses.get(
            phrase,
            {
                "success": False,
                "candidates": []
            }
        )


# --------------------------------------------------
# 1. Text normalization tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "text, expected",
    [
        ("Reliance Industries", "relianceindustries"),
        ("HDFC Bank!", "hdfcbank"),
        ("TCS.NS", "tcsns"),
        ("ROE 25.5%", "roe255"),
        ("Hello, World!", "helloworld"),
        ("", ""),
    ]
)
def test_normalize_text(text, expected):
    assert InvestIQChatbot.normalize_text(text) == expected


# --------------------------------------------------
# 2. Company question classification tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "question, expected",
    [
        ("What are the financial risks?", "risk"),
        ("Explain the company's risks", "risk"),
        ("What are its weaknesses?", "risk"),
        ("Does the company have debt concerns?", "risk"),
        ("Explain its ROE", "ratio"),
        ("What is the ROA?", "ratio"),
        ("Calculate ROCE", "ratio"),
        ("Explain debt-to-equity", "ratio"),
        ("What is the current ratio?", "ratio"),
        ("Explain profit margin", "ratio"),
        ("What is the PE ratio?", "ratio"),
        ("Explain EPS", "ratio"),
        ("Show historical performance", "historical"),
        ("What is the revenue growth?", "historical"),
        ("Explain profit growth", "historical"),
        ("Show the company's past performance", "historical"),
        ("Analyse this company", "research"),
        ("Give me a company overview", "research"),
    ]
)
def test_classify_company_question(question, expected):
    assert (
        InvestIQChatbot.classify_company_question(question)
        == expected
    )


def test_risk_classification_has_priority():
    question = "Explain the company's risk and ROE"

    assert (
        InvestIQChatbot.classify_company_question(question)
        == "risk"
    )


# --------------------------------------------------
# 3. Financial ratio identification tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "question, expected_key, expected_name",
    [
        (
            "What is the return on equity?",
            "roe",
            "Return on Equity (ROE)"
        ),
        (
            "Explain ROE",
            "roe",
            "Return on Equity (ROE)"
        ),
        (
            "What is return on capital employed?",
            "roce",
            "Return on Capital Employed (ROCE)"
        ),
        (
            "Explain ROCE",
            "roce",
            "Return on Capital Employed (ROCE)"
        ),
        (
            "What is return on assets?",
            "roa",
            "Return on Assets (ROA)"
        ),
        (
            "Explain ROA",
            "roa",
            "Return on Assets (ROA)"
        ),
        (
            "What is net profit margin?",
            "net_profit_margin",
            "Net Profit Margin"
        ),
        (
            "Explain operating profit margin",
            "operating_profit_margin",
            "Operating Profit Margin"
        ),
        (
            "What is debt-to-equity?",
            "debt_to_equity",
            "Debt-to-Equity Ratio"
        ),
        (
            "Explain debt to equity",
            "debt_to_equity",
            "Debt-to-Equity Ratio"
        ),
        (
            "What is revenue growth?",
            "revenue_growth",
            "Revenue Growth"
        ),
        (
            "Explain PE ratio",
            "pe_ratio",
            "Price-to-Earnings (P/E) Ratio"
        ),
        (
            "What is P/E ratio?",
            "pe_ratio",
            "Price-to-Earnings (P/E) Ratio"
        ),
        (
            "Explain price to earnings",
            "pe_ratio",
            "Price-to-Earnings (P/E) Ratio"
        ),
    ]
)
def test_identify_requested_ratio(
    question,
    expected_key,
    expected_name
):
    assert (
        InvestIQChatbot.identify_requested_ratio(question)
        == (expected_key, expected_name)
    )


def test_unknown_ratio_returns_original_question():
    question = "Explain the company's liquidity position"

    assert (
        InvestIQChatbot.identify_requested_ratio(question)
        == (None, question)
    )


def test_ratio_identification_is_case_insensitive():
    assert (
        InvestIQChatbot.identify_requested_ratio(
            "WHAT IS THE ROE?"
        )[0]
        == "roe"
    )


# --------------------------------------------------
# 4. Company extraction tests
# --------------------------------------------------

def create_test_chatbot(resolver):
    """
    Create a chatbot without running its real constructor.

    This avoids loading databases or initializing AI services.
    """

    chatbot = InvestIQChatbot.__new__(InvestIQChatbot)

    chatbot.stock_resolver = resolver

    return chatbot


def test_extract_company_success():
    expected = {
        "success": True,
        "company_name": "Reliance Industries Limited",
        "symbol": "RELIANCE.NS"
    }

    resolver = FakeStockResolver({
        "Reliance Industries": expected
    })

    chatbot = create_test_chatbot(resolver)

    result = chatbot.extract_company(
        "Please analyse Reliance Industries"
    )

    assert result == expected
    assert "Reliance Industries" in resolver.calls


def test_extract_company_with_punctuation():
    expected = {
        "success": True,
        "company_name": "Tata Consultancy Services",
        "symbol": "TCS.NS"
    }

    resolver = FakeStockResolver({
        "TCS": expected
    })

    chatbot = create_test_chatbot(resolver)

    result = chatbot.extract_company(
        "Analyse TCS?"
    )

    assert result == expected


def test_extract_company_multiple_candidates():
    expected = {
        "success": False,
        "message": "Multiple companies found",
        "candidates": [
            {
                "company_name": "Adani Enterprises Limited",
                "symbol": "ADANIENT.NS"
            }
        ]
    }

    resolver = FakeStockResolver({
        "Adani Enterprises": expected
    })

    chatbot = create_test_chatbot(resolver)

    result = chatbot.extract_company(
        "Analyse Adani Enterprises"
    )

    assert result == expected


def test_extract_company_not_found():
    resolver = FakeStockResolver()

    chatbot = create_test_chatbot(resolver)

    result = chatbot.extract_company(
        "Analyse an unknown company"
    )

    assert result is None


# --------------------------------------------------
# 5. Chat input validation tests
# --------------------------------------------------

def test_empty_question_validation():
    chatbot = InvestIQChatbot.__new__(InvestIQChatbot)

    result = chatbot.chat("")

    assert result == "Please enter a question."


def test_whitespace_question_validation():
    chatbot = InvestIQChatbot.__new__(InvestIQChatbot)

    result = chatbot.chat("   ")

    assert result == "Please enter a question."


def test_non_string_question_validation():
    chatbot = InvestIQChatbot.__new__(InvestIQChatbot)

    result = chatbot.chat(None)

    assert result == "Please enter a question."
