
import pytest

from backend.app.services.prompt_templates import InvestIQPrompts


@pytest.fixture
def sample_company_data():
    return {
        "company_name": "Example Limited",
        "symbol": "EXAMPLE.NS",
        "financial_data": "Revenue: 1000 crore; Net Profit: 150 crore",
        "financial_ratios": "ROE: 15%; Debt-to-Equity: 0.20",
        "historical_data": "Revenue growth: 10%",
        "validation_status": "VALID",
    }

def get_prompt_text(prompt):
    """Extract and normalize text from all prompt templates."""
    return " ".join(
        " ".join(message.prompt.template.split())
        for message in prompt.messages
    )


def test_company_analysis_prompt_formats_successfully(sample_company_data):
    prompt = InvestIQPrompts.company_analysis()

    messages = prompt.format_messages(**sample_company_data)

    assert len(messages) == 2
    assert messages[0].type == "system"
    assert messages[1].type == "human"

    combined = "\n".join(message.content for message in messages)

    assert "Example Limited" in combined
    assert "EXAMPLE.NS" in combined
    assert "Revenue: 1000 crore" in combined
    assert "VALID" in combined


def test_company_analysis_prevents_fabricated_figures():
    prompt_text = get_prompt_text(InvestIQPrompts.company_analysis())

    assert "Never invent financial figures" in prompt_text
    assert "Do not assume missing information" in prompt_text
    assert "Clearly mention data limitations" in prompt_text


def test_ratio_explanation_formats_successfully():
    prompt = InvestIQPrompts.ratio_explanation()

    messages = prompt.format_messages(
        company_name="Example Limited",
        ratio_name="Return on Equity (ROE)",
        ratio_value="15.25%",
        ratio_context='{"roe": "15.25%", "debt_to_equity": 0.20}',
    )

    assert len(messages) == 2

    combined = "\n".join(message.content for message in messages)

    assert "Example Limited" in combined
    assert "Return on Equity (ROE)" in combined
    assert "15.25%" in combined
    assert "debt_to_equity" in combined


def test_ratio_explanation_preserves_supplied_value():
    prompt = InvestIQPrompts.ratio_explanation()

    messages = prompt.format_messages(
        company_name="Example Limited",
        ratio_name="Return on Equity",
        ratio_value="18.75%",
        ratio_context='{"roe": "18.75%"}',
    )

    human_prompt = messages[1].content

    assert "Actual Calculated Ratio Value: 18.75%" in human_prompt
    assert "Use that exact value" in human_prompt


def test_ratio_explanation_discloses_unavailable_values():
    prompt = InvestIQPrompts.ratio_explanation()

    messages = prompt.format_messages(
        company_name="Example Limited",
        ratio_name="Return on Capital Employed",
        ratio_value="Not Available",
        ratio_context='{"roce": null}',
    )

    combined = "\n".join(message.content for message in messages)

    assert "Not Available" in combined
    assert "could not calculate it" in combined


def test_ratio_explanation_prevents_unsupported_conclusions():
    prompt_text = get_prompt_text(InvestIQPrompts.ratio_explanation())

    assert "Do not automatically label a ratio good or bad" in prompt_text
    assert "Do not make unsupported investment conclusions" in prompt_text
    assert "Do not infer the cause of ROE" in prompt_text
    assert "only when the supplied financial data supports" in prompt_text


def test_ratio_explanation_prevents_invented_benchmarks():
    prompt_text = get_prompt_text(InvestIQPrompts.ratio_explanation())

    assert "Do not invent industry benchmarks" in prompt_text
    assert "historical comparisons" in prompt_text


def test_risk_analysis_prompt_formats_successfully():
    prompt = InvestIQPrompts.risk_analysis()

    messages = prompt.format_messages(
        company_name="Example Limited",
        financial_data="Revenue: 1000 crore",
        financial_ratios="Debt-to-Equity: 0.20",
        historical_data="Revenue growth: 10%",
    )

    assert len(messages) == 2

    combined = "\n".join(message.content for message in messages)

    assert "Example Limited" in combined
    assert "Revenue: 1000 crore" in combined
    assert "Debt-to-Equity: 0.20" in combined


def test_risk_analysis_prevents_invented_facts():
    prompt_text = get_prompt_text(InvestIQPrompts.risk_analysis())

    assert "Do not invent facts" in prompt_text
    assert "Do not interpret missing values as zero" in prompt_text
    assert "Clearly distinguish facts from interpretations" in prompt_text


def test_historical_analysis_prompt_formats_successfully():
    prompt = InvestIQPrompts.historical_analysis()

    messages = prompt.format_messages(
        company_name="Example Limited",
        historical_data="2024 Revenue: 900 crore; 2025 Revenue: 1000 crore",
    )

    assert len(messages) == 2

    combined = "\n".join(message.content for message in messages)

    assert "Example Limited" in combined
    assert "2024 Revenue: 900 crore" in combined
    assert "2025 Revenue: 1000 crore" in combined


def test_historical_analysis_prevents_unsupported_predictions():
    prompt_text = get_prompt_text(InvestIQPrompts.historical_analysis())

    assert "Do not assume that historical trends will continue" in prompt_text
    assert "Never invent financial figures" in prompt_text
    assert "Treat missing values as unavailable, not zero" in prompt_text


@pytest.mark.parametrize(
    "prompt_method,required_placeholders",
    [
        (
            InvestIQPrompts.company_analysis,
            [
                "company_name",
                "symbol",
                "financial_data",
                "financial_ratios",
                "historical_data",
                "validation_status",
            ],
        ),
        (
            InvestIQPrompts.ratio_explanation,
            [
                "company_name",
                "ratio_name",
                "ratio_value",
                "ratio_context",
            ],
        ),
        (
            InvestIQPrompts.risk_analysis,
            [
                "company_name",
                "financial_data",
                "financial_ratios",
                "historical_data",
            ],
        ),
        (
            InvestIQPrompts.historical_analysis,
            [
                "company_name",
                "historical_data",
            ],
        ),
    ],
)
def test_all_prompt_templates_have_expected_placeholders(
    prompt_method,
    required_placeholders,
):
    prompt = prompt_method()

    actual_placeholders = set(prompt.input_variables)

    for placeholder in required_placeholders:
        assert placeholder in actual_placeholders
