
# InvestIQ – Phase 2 Recap
## Financial Data Intelligence and AI Interpretation

**Project:** InvestIQ – AI-Powered Indian Stock Research Assistant  
**Phase:** 2  
**Status:** Core implementation completed; regression tests passed.

---

# 1. Phase 2 Objective

The objective of Phase 2 was to build the financial research engine of InvestIQ.

This phase focused on collecting Indian stock market company information, retrieving financial statements, calculating financial ratios, analysing historical performance, validating financial data, and generating structured AI-powered financial research reports.

The main principle was to separate financial calculations from AI interpretation.

- Python handles financial data processing and calculations.
- The validation module checks the consistency and availability of financial data.
- AI interprets the calculated information and generates readable reports.

---

# 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main development language |
| yfinance | Stock market and financial data collection |
| Pandas | Financial statement processing |
| NumPy / Python math | Numerical operations and validation |
| Gemini API | Cloud-based AI interpretation |
| Ollama | Local AI interpretation |
| Google GenAI SDK | Gemini integration |
| Ollama Python SDK | Ollama integration |
| python-dotenv | Environment variable management |
| JSON | Structured financial information |

---

# 3. Project Architecture

The Phase 2 research pipeline follows this structure:

```text
User enters NSE stock symbol
          |
          v
Stock Information Collection
          |
          v
Financial Statement Collection
          |
          v
Financial Ratio Calculation
          |
          v
Historical Performance Analysis
          |
          v
Financial Data Validation
          |
          v
Financial Data Formatting
          |
          v
AI Financial Interpretation
          |
          v
Structured Financial Research Report
```

The AI provider is selected through the AI Manager.

```text
             AI Interpreter
                   |
                   v
                AIManager
                   |
          +--------+--------+
          |                 |
          v                 v
       Gemini             Ollama
       Provider           Provider
          |                 |
          v                 v
      Gemini API        Local Model
```

---

# 4. Implemented Modules

## 4.1 Stock Information Collection

**File:** `backend/app/financial/stock_data.py`

Implemented using the yfinance library.

Collects available company information:

- Company name
- Stock symbol
- Sector
- Industry
- Current market price
- Market capitalization
- P/E ratio
- EPS
- Book value
- Dividend yield
- Trading currency
- Financial reporting currency

The module also handles missing information and data retrieval errors.

## 4.2 Financial Statement Collection

**File:** `backend/app/financial/financial_statements.py`

Collects three major financial statements:

### Income Statement

- Total revenue
- Gross profit
- Operating income
- Net income
- Other available income metrics

### Balance Sheet

- Total assets
- Total liabilities
- Stockholders' equity
- Current assets
- Current liabilities
- Total debt

### Cash Flow Statement

- Operating cash flow
- Investing cash flow
- Financing cash flow
- Capital expenditure
- Other available cash flow metrics

Financial statement data is retrieved for available reporting periods.

## 4.3 Financial Ratio Calculator

**File:** `backend/app/financial/ratio_calculator.py`

Implemented Python-based financial calculations.

Supported metrics include:

1. Revenue Growth
2. Net Profit Margin
3. Operating Profit Margin
4. Return on Equity (ROE)
5. Return on Capital Employed (ROCE)
6. Debt-to-Equity Ratio
7. Price-to-Earnings Ratio (P/E)

### Important improvements

- Added safe division to prevent division-by-zero errors.
- Added numerical validation to prevent invalid calculations.
- Added support for alternative financial statement metric names.
- Added average equity calculations where previous-period data is available.
- Added average capital employed calculations where required data is available.
- Added special handling for banking companies.

### Banking company handling

Banks have different financial structures from non-financial companies.

Therefore, conventional industrial ratios such as operating profit margin, ROCE, and debt-to-equity are not presented as directly comparable banking metrics.

Bank-specific interpretation notes are included where appropriate.

## 4.4 Historical Performance Analyzer

**File:** `backend/app/financial/historical_analyzer.py`

Analyses historical financial performance using available annual data.

Implemented analysis includes:

- Historical revenue
- Historical net income
- Revenue growth
- Profit growth
- Revenue CAGR
- Historical performance trends

CAGR represents the compound annual growth rate over the available comparison period.

## 4.5 Financial Data Validator

**File:** `backend/app/financial/data_validator.py`

The validation module checks the quality and consistency of collected financial data.

Implemented checks:

- Availability of important financial statements
- Availability of reporting periods
- Valid numerical values
- Revenue availability
- Net income availability
- Total assets availability
- Balance sheet reconciliation
- Cash flow statement availability

### Validation statuses

| Status | Meaning |
|---|---|
| VALID | Implemented internal validation checks passed |
| WARNING | Data is incomplete or some checks raised concerns |
| INVALID | Important validation requirements failed |

Balance sheet reconciliation uses compatible liability and equity values with an implemented tolerance.

A VALID status does not mean that the original financial data has been independently audited.

## 4.6 Financial Formatter

**File:** `backend/app/financial/financial_formatter.py`

Implemented currency-aware financial formatting.

Supported currencies include:

- INR – ₹
- USD – $
- GBP – £
- EUR – €

Implemented formatting helpers include:

- `format_currency_amount()`
- `format_currency_crore()`
- `format_currency_lakh_crore()`
- INR-compatible formatting helpers
- `format_financial_amount()`

### Multi-currency handling

A company's trading currency and financial reporting currency can be different.

For example:

- Infosys trading currency: INR
- Infosys financial reporting currency: USD

The system handles these separately.

Market information is formatted using the trading currency, while financial statements and historical financial amounts use the reporting currency.

No automatic foreign exchange conversion is performed.

## 4.7 AI Financial Interpreter

**File:** `backend/app/financial/ai_interpreter.py`

This module combines the outputs of the financial research modules and sends structured information to the AI provider.

It prepares a financial research prompt and generates a structured company report.

### Report sections

1. Company Overview
2. Financial Performance
3. Financial Ratio Analysis
4. Historical Performance
5. Financial Strengths
6. Financial Risks and Weaknesses
7. Data Quality and Limitations
8. Overall Financial Assessment

### Improvements

- Financial figures are calculated before AI interpretation.
- Financial data is formatted using the appropriate currency.
- Missing data is handled.
- Financial statement formatting was improved.
- Duplicate net income labels with identical formatted values are grouped to reduce repetitive reporting.
- Distinct net income values are retained.
- Banking company context is included in the research prompt.

The AI is expected to interpret supplied information rather than independently invent financial figures.

---

# 5. AI Provider Integration

Phase 1 introduced the AI provider architecture. During Phase 2, the provider implementations and error handling were improved and tested.

## 5.1 AI Manager

**File:** `backend/app/services/ai_manager.py`

The AI Manager controls which AI provider is used.

Provider selection is configured through `.env`.

```env
AI_PROVIDER=gemini
```

Or:

```env
AI_PROVIDER=ollama
```

Implemented features:

- Provider selection
- Provider initialization
- Unsupported provider detection
- Missing configuration checks
- Prompt validation
- Empty response validation
- Response type validation
- Provider-specific exception handling

## 5.2 Gemini Provider

**File:** `backend/app/providers/gemini_provider.py`

Uses Google's Gemini API.

Implemented checks:

- Gemini API key availability
- Model configuration availability
- Client initialization errors
- Prompt validation
- API error handling
- Empty response handling
- Response type validation

Gemini successfully generated financial research reports during Phase 2 testing.

## 5.3 Ollama Provider

**File:** `backend/app/providers/ollama_provider.py`

Uses a locally installed Ollama model.

Configured model:

```env
OLLAMA_MODEL=llama3.2:1b
```

Implemented checks:

- Model configuration availability
- Prompt validation
- Ollama server and request error handling
- Response availability
- Response type validation
- Empty response handling

Ollama successfully generated a financial research report during Phase 2 testing.

## 5.4 Provider Switching

Both providers were tested independently.

The application can switch between Gemini and Ollama by changing the `AI_PROVIDER` variable in `.env`.

This keeps provider-specific implementation separate from the financial research logic.

---

# 6. Testing and Verification

The integration test script is:

`backend/scripts/test_ai_interpreter.py`

Run the script using:

```powershell
python -m backend.scripts.test_ai_interpreter RELIANCE.NS
```

The test executes the complete research pipeline:

1. Collect financial information.
2. Calculate financial ratios.
3. Analyse historical performance.
4. Validate financial data.
5. Generate AI financial interpretation.
6. Display the financial research report.

## 6.1 Final Regression Test Results

Four Indian listed companies were tested.

| Company | NSE Symbol | Test Result | Validation |
|---|---|---|---|
| Reliance Industries | RELIANCE.NS | PASSED | VALID |
| Tata Consultancy Services | TCS.NS | PASSED | VALID |
| Infosys | INFY.NS | PASSED | VALID |
| HDFC Bank | HDFCBANK.NS | PASSED | VALID |

All four companies successfully completed the integration test in the latest reported runs.

## 6.2 AI Provider Testing

| AI Provider | Test Company | Result |
|---|---|---|
| Gemini | HDFC Bank | PASSED |
| Ollama | HDFC Bank | PASSED |

Both AI providers successfully generated financial research reports.

## 6.3 Currency Formatting Test

The financial formatter was tested with INR and USD examples.

Example outputs:

```text
$2,015.80 crore
₹2,67,021.00 crore
```

The formatter successfully handled different reporting currencies.

---

# 7. Important Technical Decisions

## 7.1 Financial Calculations Are Separate from AI

Financial ratios are calculated using Python rather than asking the AI model to calculate them from raw statements.

This improves consistency and makes calculations easier to test.

## 7.2 Provider Abstraction

The AI Manager separates AI provider selection from financial research logic.

This makes it easier to add another AI provider in the future.

## 7.3 Banking Company Support

Banks are handled differently from non-financial companies because their financial structures and ratio interpretations differ.

## 7.4 Currency Separation

Trading currency and financial reporting currency are stored and used separately.

This avoids incorrectly displaying financial statements in the stock's trading currency.

## 7.5 Financial Data Validation

The application checks important financial information before using it in AI interpretation.

This helps identify incomplete or inconsistent information.

---

# 8. Known Limitations

- Financial data depends on Yahoo Finance and yfinance availability.
- Data may be delayed, incomplete, or incorrectly classified by the source.
- Validation checks do not constitute an independent financial audit.
- Some financial ratios may be unavailable due to missing statement values.
- Financial ratios require sector-specific interpretation.
- Bank-specific metrics need further development.
- No foreign exchange conversion is implemented.
- AI-generated report wording may vary between runs.
- AI explanations can still require review for ambiguous financial statement labels.
- Groq provider integration is pending.
- News research and annual report document analysis are not yet implemented.
- Frontend and production deployment are future development tasks.

---

# 9. Files Implemented in Phase 2

```text
backend/
│
├── app/
│   ├── financial/
│   │   ├── stock_data.py
│   │   ├── financial_statements.py
│   │   ├── ratio_calculator.py
│   │   ├── historical_analyzer.py
│   │   ├── data_validator.py
│   │   ├── financial_formatter.py
│   │   └── ai_interpreter.py
│   │
│   ├── providers/
│   │   ├── gemini_provider.py
│   │   └── ollama_provider.py
│   │
│   └── services/
│       └── ai_manager.py
│
└── scripts/
    └── test_ai_interpreter.py
```

This is the main Phase 2 module list. Other project configuration and support files are maintained separately.

---

# 10. Phase 2 Completion Summary

The main objective of Phase 2 was to develop a working financial research engine.

The implementation now supports:

- Indian stock information collection
- Financial statement retrieval
- Python-based financial ratio calculation
- Historical financial analysis
- Financial data validation
- Currency-aware financial formatting
- AI-powered financial interpretation
- Gemini and Ollama provider switching
- Multi-company regression testing

Four companies successfully passed the latest reported integration tests with VALID validation status.

Both AI providers were independently tested.

**Phase 2 core implementation and regression testing are completed.**

---

# 11. Next Phase

## Phase 3 – Planned Development

Phase 3 will be planned after reviewing the completed Phase 1 and Phase 2 architecture.

Potential future improvements include:

- Better financial research capabilities
- Company comparison
- Annual report and PDF analysis
- News and market event research
- Structured AI output
- More robust error handling and testing
- Agent-based research workflows

The exact Phase 3 scope and architecture will be finalised before implementation.

---

# 12. Important Disclaimer

InvestIQ is an educational financial research automation project.

It uses third-party financial information and automated calculations. Its reports are not independently audited financial statements, guaranteed predictions, or personalised investment recommendations.

Financial information should be independently verified before making investment decisions.

---

**End of Phase 2 Recap**
