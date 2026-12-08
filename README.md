# InvestIQ – AI-Powered Indian Stock Research Assistant

InvestIQ is an AI-powered financial research application designed to help users understand and analyse Indian stock market companies.

It collects company information and financial statements, calculates financial ratios using Python, validates financial data, analyses historical performance, and uses AI to generate structured financial research reports.

The application includes a React frontend, Flask backend APIs, an AI research chatbot, and a browser-based stock watchlist.

**Core principle:** Financial figures and calculations come from the data and Python calculation layers. AI is used to interpret and explain the supplied information, not to invent financial figures.

## Project Objectives

- Collect financial information about Indian listed companies.
- Retrieve income statements, balance sheets, and cash flow statements.
- Calculate important financial ratios.
- Analyse historical financial performance.
- Validate financial data and balance sheet consistency.
- Generate structured AI-powered financial research reports.
- Support multiple AI providers.
- Provide a web interface for stock research and AI interaction.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| React.js | Frontend user interface |
| Vite | Frontend development and production build |
| Flask | Backend REST API |
| JavaScript | Frontend application logic |
| yfinance | Stock and financial statement data |
| Pandas | Financial data processing |
| Gemini | Cloud AI provider |
| Ollama | Local AI provider |
| Google GenAI SDK | Gemini integration |
| Ollama Python SDK | Local model integration |
| Axios | Frontend API communication |
| CSS | Frontend styling |
| pytest | Backend testing |
| ESLint | Frontend code quality checks |

## Implemented Features

### 1. AI Provider Integration

InvestIQ supports two AI providers:

- **Gemini:** Cloud-based AI through Google's Gemini API.
- **Ollama:** Local AI through an installed Ollama model.

The AI Manager selects the provider through the `AI_PROVIDER` environment variable.

### 2. Stock Information Collection

Uses Yahoo Finance through yfinance to retrieve available company information, including:

- Company name
- Sector and industry
- Current market price
- Market capitalization
- P/E ratio
- EPS
- Book value
- Dividend yield

### 3. Financial Statement Collection

Collects available financial information from:

- Income statement
- Balance sheet
- Cash flow statement

### 4. Financial Ratio Calculation

Python calculates available metrics, including:

- Revenue growth
- Net profit margin
- Operating profit margin
- Return on equity (ROE)
- Return on capital employed (ROCE)
- Debt-to-equity ratio
- P/E ratio

Conventional industrial ratios are handled differently for banks because their financial structures differ from non-financial companies.

### 5. Historical Financial Analysis

Analyses available annual financial information, including historical revenue, net income, revenue growth, profit growth, and revenue CAGR.

### 6. Financial Data Validation

Internal validation checks include:

- Availability of important financial metrics
- Valid numerical values
- Reporting period checks
- Balance sheet reconciliation
- Missing data identification

Validation statuses:

- `VALID`
- `WARNING`
- `INVALID`

A `VALID` status means the implemented internal checks passed. It does not independently verify or audit the original data source.

### 7. Financial Formatting

Financial statement amounts are formatted using the provider-reported financial reporting currency.

Trading currency and financial reporting currency are handled separately. No foreign exchange conversion is performed.

### 8. AI Financial Research Reports

The AI interpreter generates structured financial reports covering:

1. Company Overview
2. Financial Performance
3. Financial Ratio Analysis
4. Historical Performance
5. Financial Strengths
6. Financial Risks and Weaknesses
7. Data Quality and Limitations
8. Overall Financial Assessment

### 9. Flask REST API

The Flask backend exposes endpoints for:

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Backend health check |
| `/api/research` | POST | Generate company financial research |
| `/api/chat` | POST | Submit a question to the AI research chatbot |

### 10. React Frontend

The frontend provides:

- Dashboard and application navigation.
- Stock Research page connected to the research API.
- AI Research Chat connected to the chatbot API.
- Watchlist with add and remove functionality.
- Duplicate stock entry prevention.
- Direct navigation from a watchlist stock to its research page.
- Browser local storage for watchlist persistence.
- Responsive layouts.

The watchlist currently uses browser local storage and is not synchronized across accounts or devices.

## Project Structure

```text
InvestIQ/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── financial/
│   │   ├── providers/
│   │   └── services/
│   ├── scripts/
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── context/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   └── App.css
│   └── package.json
├── docs/
│   ├── Phase-1.md
│   ├── Phase-2.md
│   ├── Phase-3.md
│   ├── Phase-4.md
│   └── Phase-5.md
├── data/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

This is a high-level structure; additional modules and scripts may exist.

## Installation and Setup

### 1. Open the project

```powershell
cd C:\Users\aswan\Desktop\InvestIQ
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure backend environment variables

Create a `.env` file in the project root.

Example:

```env
AI_PROVIDER=gemini

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_available_gemini_model

OLLAMA_MODEL=llama3.2:1b
```

Keep actual API keys private. Never commit `.env` to Git.

For Ollama, install Ollama and download the configured model before using it.

### 5. Install frontend dependencies

```powershell
cd frontend
npm install
```

Create `frontend/.env` if needed:

```env
VITE_API_BASE_URL=http://127.0.0.1:5000/api
```

Do not put private AI provider API keys in frontend environment variables.

## Running InvestIQ

### 1. Start