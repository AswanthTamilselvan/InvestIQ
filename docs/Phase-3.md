# InvestIQ – Phase 2 and Phase 3 Documentation

**Project:** InvestIQ – Indian Stock Market Research Automation Agent  
**Documentation status:** Phase 3 completed; Phase 2 follow-up items recorded  
**Project root:** `C:\Users\aswan\Desktop\InvestIQ`

---

# 1. Phase 2 – Financial Research Engine

## 1.1 Objective

Phase 2 focused on developing the financial research engine of InvestIQ. It collects Indian stock market data, retrieves financial statements, calculates financial ratios, evaluates historical performance, validates financial data, and generates AI-assisted financial research reports.

## 1.2 Implemented features

| Feature | Description | Status |
|---|---|---|
| Stock data retrieval | Retrieves stock information using Yahoo Finance | Completed |
| Financial statements | Retrieves financial statement information | Completed |
| Financial ratio calculator | Calculates important financial ratios | Completed |
| Historical analyzer | Evaluates historical financial performance | Completed |
| Data validator | Checks financial data for invalid or missing values | Completed |
| Financial formatter | Formats financial information for research | Completed |
| Stock symbol resolver | Resolves company names and NSE symbols using the NSE database | Completed |
| AI interpreter | Coordinates financial analysis and AI report generation | Completed |
| AI manager | Manages AI provider integration | Completed |
| Prompt templates | Provides structured prompts for financial analysis | Completed |

## 1.3 Financial ratios

The financial research engine supports analysis of metrics including:

- Return on Equity (ROE)
- Return on Assets (ROA)
- Return on Capital Employed (ROCE)
- Net Profit Margin
- Operating Profit Margin
- Debt-to-Equity Ratio
- Current Ratio
- Price-to-Earnings Ratio (P/E)
- Earnings Per Share (EPS)
- Revenue Growth

## 1.4 Financial research workflow

1. Validate the requested stock symbol.
2. Retrieve stock information.
3. Retrieve financial statements.
4. Calculate financial ratios.
5. Analyze historical performance.
6. Validate the collected data.
7. Format the financial information.
8. Stop the analysis if financial data is invalid.
9. Prepare the AI research prompt.
10. Generate the financial research report.
11. Return the structured analysis result.

## 1.5 Phase 2 testing results

**Previously confirmed baseline:**

- Tests passed: 309
- Tests failed: 0
- Overall test coverage: 82%
- Six core financial modules achieved 100% coverage.

The six modules were:

- `data_validator.py`
- `financial_formatter.py`
- `financial_statements.py`
- `historical_analyzer.py`
- `ratio_calculator.py`
- `stock_data.py`

These results represent the previously tested Phase 2 baseline, before the latest Phase 3 memory changes.

## 1.6 Phase 2 – Pending verification and future improvements

The following items should remain on the Phase 2 follow-up list. They are not being represented as confirmed defects.

### A. Items requiring verification

| Item | Purpose | Status |
|---|---|---|
| BSE symbol integration | Verify end-to-end `.BO` symbol support in financial analysis | Needs verification |
| NSE symbol database refresh | Verify download failure handling and cache refresh behaviour | Needs verification |
| Financial data availability | Verify handling of incomplete or unavailable statements | Needs verification |
| Currency consistency | Verify currency handling across different data sources | Needs verification |
| Historical data edge cases | Verify behaviour when historical data is insufficient | Needs verification |
| Live data reliability | Verify behaviour when Yahoo Finance is unavailable or returns incomplete data | Needs verification |

### B. Optional improvements postponed

1. Add additional financial ratios and valuation metrics.
2. Improve financial data source reliability through alternative data providers.
3. Add stronger historical financial comparisons.
4. Improve error logging and diagnostics.
5. Expand test coverage in lower-coverage AI provider modules.
6. Add automated monitoring for financial data retrieval failures.
7. Improve support for additional Indian market securities and exchanges.
8. Add more comprehensive financial report validation.

These improvements can be addressed in future development without blocking the completion of the existing Phase 2 implementation.

---

# 2. Phase 3 – Research Chatbot

## 2.1 Objective

Phase 3 introduced an interactive AI-powered research chatbot to InvestIQ.

The chatbot allows users to ask general financial questions, research Indian companies, understand financial ratios, examine company risks, and ask follow-up questions using previous conversation context.

## 2.2 Implemented features

| Feature | Description | Status |
|---|---|---|
| General financial chatbot | Answers general financial questions | Completed |
| Company identification | Identifies companies from user questions | Completed |
| Company research | Uses the Phase 2 financial research engine | Completed |
| Risk analysis | Generates company-specific risk analysis | Completed |
| Historical analysis | Explains historical financial performance | Completed |
| Ratio explanations | Explains requested financial ratios using available data | Completed |
| Follow-up questions | Understands follow-up questions about previously discussed companies | Completed |
| Conversation memory | Stores previous user and assistant messages | Completed |
| Session management | Maintains separate histories for different sessions | Completed |
| Conversation history in prompts | Provides relevant previous messages to the AI model | Completed |
| History limits | Retains only the configured number of recent messages | Completed |
| Clear conversation | Supports clearing an individual session's history | Completed |

## 2.3 Phase 3 architecture

The chatbot integrates the following components:

- `chatbot.py` – Main chatbot logic and question routing.
- `conversation_memory.py` – Conversation history and session management.
- `langchain_manager.py` – AI model initialization and response generation.
- `prompt_templates.py` – Structured prompts for specialized financial analysis.
- `stock_symbol_resolver.py` – Company identification and symbol resolution.
- Phase 2 financial modules – Financial data retrieval, validation, calculations, and research reports.

## 2.4 Chatbot workflow

1. Receive the user's question.
2. Validate the question.
3. Retrieve the conversation history for the requested session.
4. Attempt to identify a company in the question.
5. Save the company context for that session when identified.
6. If the question is a follow-up without an explicit company, reuse the previous company context when available.
7. Classify the request as general financial discussion or company-related analysis.
8. For company-related questions, invoke the Phase 2 financial research engine.
9. Select the relevant research, risk, historical, or ratio analysis prompt.
10. Include relevant conversation history in the AI prompt.
11. Generate the response using the configured AI model.
12. Store the completed user-assistant exchange in conversation memory.
13. Return the response.

## 2.5 Conversation memory

The `ConversationMemory` class manages conversation history separately for each session.

Its main methods are:

| Method | Purpose |
|---|---|
| `get_history()` | Retrieves a session's conversation history |
| `add_exchange()` | Stores a user message and assistant response |
| `clear_history()` | Clears the selected session's history |
| `validate_session_id()` | Validates the session identifier |

Additional behaviour:

- Uses separate session identifiers.
- Limits the number of stored messages.
- Returns copies of stored history.
- Rejects invalid session identifiers.
- Rejects empty user and assistant messages.
- Allows one session to be cleared without affecting another.

**Current implementation note:** Conversation memory is in application memory. It is not yet documented as persistent storage across application restarts.

## 2.6 Phase 3 manual testing

The manual chatbot memory test was executed using:

`backend/scripts/test_chatbot_memory.py`

The test demonstrated:

1. User 1 asked for Reliance analysis.
2. User 1 asked, "What about its risks?"
3. The chatbot understood the follow-up as referring to Reliance.
4. User 2 asked a separate question about inflation.
5. User 2's conversation remained separate from User 1's conversation.
6. Both sessions maintained their own conversation histories.

**Result:** Manual end-to-end functionality verified.

## 2.7 Phase 3 automated testing

The following command was executed:

```powershell
python -m pytest backend/scripts/test_chatbot_unit.py backend/scripts/test_chatbot_integration.py backend/scripts/test_conversation_memory_unit.py -v
```

**Confirmed test results:**

| Test category | Result |
|---|---:|
| Chatbot unit tests | Passed |
| Chatbot integration tests | Passed |
| Conversation memory tests | Passed |
| Total tests | 71 |
| Passed | 71 |
| Failed | 0 |
| Execution time | 2.00 seconds |

There were 17 deprecation warnings from the external LangSmith dependency. These did not cause test failures.

<END_PHASE3_TEST_RESULT>

## 2.8 Phase 3 – Future improvements

The following are optional enhancements, not blockers for the current Phase 3 completion:

1. Persistent conversation storage using MySQL.
2. Conversation history retrieval after application restarts.
3. A dedicated API endpoint for chatbot interaction, if required by the application architecture.
4. User authentication and authorization integration.
5. Conversation export and deletion functionality.
6. Improved handling of ambiguous company names.
7. Better handling of unrelated follow-up questions.
8. More advanced context management for long conversations.
9. Streaming AI responses.
10. Chatbot response evaluation and quality monitoring.

---

# 3. Phase 2 and Phase 3 Integration

Phase 3 builds on the financial research engine developed in Phase 2.

The chatbot does not independently calculate all company financial metrics. It reuses the existing financial research modules and sends the relevant information to the AI model for interpretation.

**Integration flow:**

User question → Chatbot → Company identification → Phase 2 Financial Engine → Financial Report → Prompt Templates → AI Model → Chatbot Response → Conversation Memory

This separation keeps financial calculations and chatbot interaction logic independent.

---

# 4. Project Status Summary

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Initial project foundation | Previously completed |
| Phase 2 | Financial Research Engine | Implemented; follow-up verification and improvements recorded |
| Phase 3 | Research Chatbot | Completed and tested |

## Phase 3 completion criteria

- [x] General financial chatbot
- [x] Company identification
- [x] Company financial research integration
- [x] Risk analysis
- [x] Historical analysis
- [x] Financial ratio explanations
- [x] Follow-up question handling
- [x] Conversation memory
- [x] Separate user sessions
- [x] Conversation history in AI prompts
- [x] Manual end-to-end testing
- [x] Automated chatbot tests
- [x] 71 tests passed

---

# 5. Recommended Future Development

The next development phase should build on the completed financial engine and chatbot.

The Phase 2 follow-up items should be prioritized separately from new features. Optional improvements should not be treated as unfinished core functionality.

Before starting the next phase, maintain the following project records:

- Phase 2 documentation and follow-up list.
- Phase 3 implementation and test results.
- Future improvements backlog.
- Updated project-wide test results after any major integration changes.

**Final status:** Phase 3 Research Chatbot implementation and its dedicated automated tests are complete. Phase 2 follow-up items are recorded for future verification and improvement.