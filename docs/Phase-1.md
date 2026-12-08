Absolutely. Before starting Phase 2, let's create a complete recap of **InvestIQ – Phase 1: Foundation and AI Provider Integration**.

You can use this as your Phase 1 documentation and refer back to it whenever you need to understand what we've built.

# **InvestIQ – Phase 1 Complete Recap**

# **Phase 1**

**Foundation, Python setup and AI Provider Integration**

Cloud AI – Gemini 3.5 Flash-Lite

Working

Local AI – Ollama llama3.2:1b

Working

AI Manager

Working

Groq integration

Pending

## **1. What is InvestIQ?**

**InvestIQ – AI-Powered Indian Stock Research Assistant**

Our goal is to build an application that helps users research Indian stock market companies using financial data, company reports, news and AI.

For example, a user could ask:

- Explain the financial performance of Reliance Industries.
- Compare the revenue growth of two companies.
- Summarise a company's annual report.
- Explain a company's debt-to-equity ratio.
- Show important financial trends over the last five years.

InvestIQ will collect information, calculate financial metrics using Python, and use AI to explain the results.

**Important design principle:** AI should explain financial data, not invent it. Financial figures and calculations must come from verified data sources and our Python calculation layer.

## **2. Technology stack**

These are the technologies selected for our project.

| Technology | Purpose                             |
| ---------- | ----------------------------------- |
| Python     | Main programming language           |
| Gemini     | Cloud-based AI                      |
| Ollama     | Run AI models locally               |
| Groq       | Additional AI provider, later       |
| LangChain  | LLM application development         |
| LangGraph  | AI agent workflows                  |
| Pydantic   | Data validation                     |
| ChromaDB   | Vector database for document search |
| Flask      | Backend API                         |
| React.js   | Frontend                            |
| MySQL      | Application database                |
| Vercel     | Frontend deployment                 |
| Render     | Backend deployment                  |

We haven't implemented all these technologies yet. Phase 1 focused on Python setup and connecting the initial AI providers.

## **3. Development environment setup**

Your development environment:

| Component           | Your setup  |
| ------------------- | ----------- |
| Operating system    | Windows 11  |
| Code editor         | VS Code     |
| Python              | 3.14.3      |
| Virtual environment | `.venv`     |
| Node.js             | 20.13.1     |
| npm                 | 10.5.2      |
| Local AI            | Ollama      |
| Local model         | llama3.2:1b |

### **Why did we create a virtual environment?**

A virtual environment keeps project dependencies separate from other Python projects.

We created it using:

```
python -m venv .venv
```

Activated it using:

```
.\.venv\Scripts\Activate.ps1
```

Your terminal displays:

```
(.venv) PS C:\Users\aswan\Desktop\InvestIQ>
```

The `(.venv)` indicates that the virtual environment is active.

We also upgraded pip:

```
python -m pip install --upgrade pip
```

## **4. Project folder structure**

We created the following structure:

```
InvestIQ/
│
├── .venv/
│
├── backend/
│   ├── __init__.py
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   │
│   │   ├── providers/
│   │   │   ├── __init__.py
│   │   │   ├── gemini_provider.py
│   │   │   └── ollama_provider.py
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── ai_manager.py
│   │   │
│   │   ├── config/
│   │   └── utils/
│   │
│   └── scripts/
│       ├── __init__.py
│       ├── test_providers.py
│       ├── test_ollama.py
│       ├── list_gemini_models.py
│       ├── test_gemini_provider.py
│       ├── test_ollama_provider.py
│       └── test_ai_manager.py
│
├── docs/
├── data/
├── tests/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Some scripts were created during troubleshooting and testing. Your actual folder may contain additional files.

### **Understanding the main folders**

- `providers/`: Individual AI provider integrations.
- `services/`: Application services, such as AI Manager.
- `config/`: Application configuration.
- `utils/`: Reusable helper functions.
- `scripts/`: Development and testing scripts.
- `tests/`: Automated project tests.
- `data/`: Local data storage during development.
- `docs/`: Project documentation.

## **5. Python libraries installed**

We installed five libraries:

```
pip install google-genai groq ollama python-dotenv pydantic
```

Your `requirements.txt` contains:

```
google-genai
groq
ollama
python-dotenv
pydantic
```

What each library does:

| Library         | Explanation                                      |
| --------------- | ------------------------------------------------ |
| `google-genai`  | Connects Python to Google's Gemini API.          |
| `groq`          | Python SDK for Groq API integration.             |
| `ollama`        | Communicates with locally running Ollama models. |
| `python-dotenv` | Reads configuration values from `.env`.          |
| `pydantic`      | Validates data using Python models.              |

We installed Groq's Python package, but haven't completed its API integration because of the account permission issue.

## **6. API key and environment configuration**

We created a `.env` file in the main project directory.

It contains configuration similar to:

```
GEMINI_API_KEY=your_actual_api_key

GEMINI_MODEL=gemini-3.5-flash-lite

OLLAMA_MODEL=llama3.2:1b

AI_PROVIDER=gemini

GROQ_API_KEY=
GROQ_MODEL=
```

Your actual Gemini API key should remain private.

We also created `.env.example` as a template without real credentials:

```
GEMINI_API_KEY=
GROQ_API_KEY=

GEMINI_MODEL=
GROQ_MODEL=

OLLAMA_MODEL=llama3.2:1b

AI_PROVIDER=gemini
```

### **Why do we use&#x20;**`.env`**?**

We shouldn't hardcode API keys or configuration directly into Python source code.

Instead, we use:

```
import osapi_key = os.getenv("GEMINI_API_KEY")
```

This reads the value from the environment.

Our `.gitignore` contains:

```
.venv/
.env
__pycache__/
*.pyc
.pytest_cache/
data/*
```

This prevents sensitive credentials and unnecessary generated files from being committed to Git.

## **7. Ollama installation and configuration**

We installed Ollama to run an AI model locally.

Initially, PowerShell couldn't recognise the `ollama` command because its installation directory wasn't in PATH.

We resolved this by adding the Ollama installation directory to PATH.

We then downloaded:

```
ollama run llama3.2:1b
```

We verified that the model was available using:

```
ollama list
```

We also tested the model with a question about the Indian stock market and successfully received a response.

**What we learned:** Unlike Gemini, Ollama can run a supported model locally without sending prompts to a cloud AI API.

## **8. Gemini API integration**

We initially configured:

```
GEMINI_MODEL=gemini-3.8-flash
```

We encountered temporary `503 UNAVAILABLE` errors.

We then listed the models accessible to your API key using:

`backend/scripts/list_gemini_models.py`

```
import osfrom dotenv import load_dotenvfrom google import genaiload_dotenv()client = genai.Client(    api_key=os.getenv("GEMINI_API_KEY"))for model in client.models.list():    print(model.name)
```

Your account returned several available model names.

When we attempted Gemini 2.5 Flash, the API returned:

```
404 NOT_FOUND

This model is no longer available to new users.
Please update your code to use models/gemini-3.5-flash-lite.
```

We followed Google's recommendation.

Our final working configuration became:

```
GEMINI_MODEL=gemini-3.5-flash-lite
```

We successfully generated responses using Gemini.

## **9. Building the Gemini provider**

We created:

`backend/app/providers/gemini_provider.py`

The code:

```
import osfrom dotenv import load_dotenvfrom google import genaiclass GeminiProvider:    def __init__(self):        load_dotenv()        api_key = os.getenv("GEMINI_API_KEY")        self.model = os.getenv("GEMINI_MODEL")        if not api_key:            raise ValueError("GEMINI_API_KEY is missing from .env")        if not self.model:            raise ValueError("GEMINI_MODEL is missing from .env")        self.client = genai.Client(api_key=api_key)    def generate_response(self, prompt):        response = self.client.models.generate_content(            model=self.model,            contents=prompt        )        return response.text
```

### **What did we learn?**

**Class:** A blueprint for creating objects.

**Object:** An instance of a class.

**Constructor:** `__init__()` runs when an object is created.

**Environment variable:** A configuration value stored outside the Python code.

**API client:** An object that allows our application to communicate with an external API.

**Method:** A function defined inside a class.

We tested the provider successfully.

## **10. Building the Ollama provider**

We created:

`backend/app/providers/ollama_provider.py`

The code:

```
import osfrom dotenv import load_dotenvfrom ollama import chatclass OllamaProvider:    def __init__(self):        load_dotenv()        self.model = os.getenv("OLLAMA_MODEL")        if not self.model:            raise ValueError("OLLAMA_MODEL is missing from .env")    def generate_response(self, prompt):        response = chat(            model=self.model,            messages=[                {                    "role": "user",                    "content": prompt                }            ]        )        return response.message.content
```

### **Important concepts**

- `chat()` sends messages to the local Ollama model.
- `messages` contains the conversation.
- `role` identifies who sent the message.
- `content` contains the actual prompt.
- `response.message.content` extracts the model's answer.

We tested this provider successfully as well.

## **11. Building the AI Manager**

This was one of the most important parts of Phase 1.

We created:

`backend/app/services/ai_manager.py`

Our initial implementation selected the provider through a constructor argument.

We then improved it to read the provider from `.env`.

The latest implementation:

```
import osfrom dotenv import load_dotenvfrom backend.app.providers.gemini_provider import GeminiProviderfrom backend.app.providers.ollama_provider import OllamaProviderclass AIManager:    def __init__(self):        load_dotenv()        provider = os.getenv("AI_PROVIDER", "gemini")        self.provider_name = provider.lower()        if self.provider_name == "gemini":            self.ai_provider = GeminiProvider()        elif self.provider_name == "ollama":            self.ai_provider = OllamaProvider()        else:            raise ValueError(                f"Unsupported AI provider: {provider}"            )    def generate_response(self, prompt):        return self.ai_provider.generate_response(prompt)
```

### **How does it work?**

When `.env` contains:

```
AI_PROVIDER=gemini
```

The AI Manager selects Gemini.

When `.env` contains:

```
AI_PROVIDER=ollama
```

The AI Manager selects Ollama.

The important thing is that the rest of our application doesn't need to know which provider is being used.

### **Example usage**

```
from backend.app.services.ai_manager import AIManagerai = AIManager()answer = ai.generate_response(    "Explain market capitalisation.")print(answer)
```

We tested the AI Manager successfully with both providers before making the provider configurable.

The latest configurable version was provided, but you hadn't yet confirmed running its two `.env` configurations separately. That is a small verification item, not a reason to redo Phase 1.

## **12. What is the architecture we built?**

## **InvestIQ AI Provider Architecture**

**InvestIQ Application**

Requests an AI response

**AI Manager**

Selects the configured AI provider

**Gemini Provider**

Cloud API

Tested

**Ollama Provider**

Local model

Tested

**Generated AI Response**

This architecture demonstrates an important software engineering concept: **abstraction and separation of concerns**.

We can add new providers without making the entire application dependent on one AI service.

One future improvement will be a formal shared provider interface and consistent error handling. Our current AI Manager is a simple first implementation.

# **13. What did we learn from Phase 1?**

These are the concepts you should understand before moving forward.

| Concept                    | What you should be able to explain              |
| -------------------------- | ----------------------------------------------- |
| Python virtual environment | Why project dependencies are isolated           |
| pip                        | How Python libraries are installed              |
| API                        | How two software applications communicate       |
| API key                    | How an application authenticates with a service |
| `.env`                     | How configuration and secrets are stored        |
| Python class               | How reusable objects are created                |
| Constructor                | What `__init__()` does                          |
| Object                     | An instance of a class                          |
| Method                     | A function inside a class                       |
| Exception handling         | How errors are managed                          |
| AI provider                | A service that connects to an AI model          |
| AI Manager                 | How the application selects an AI provider      |
| Abstraction                | Hiding provider-specific implementation details |

## **14. Phase 1 interview preparation**

Here are some questions you should be able to answer naturally.

**Q1. What is your InvestIQ project?**

InvestIQ is an AI-powered Indian stock research assistant. It is designed to help users research listed companies by collecting financial information, analysing company reports and using AI to explain financial metrics. We are building it with Python and multiple AI providers, with the aim of providing reliable, source-backed research.

**Q2. Why did you integrate multiple AI providers?**

I integrated multiple providers to avoid depending on a single AI service. Currently, InvestIQ supports Gemini as a cloud provider and Ollama as a local provider. I created an AI Manager to switch between them through configuration.

**Q3. Why did you use Ollama?**

Ollama allows us to run an AI model locally. It is useful for experimentation and testing without relying on a cloud API for every request.

**Q4. What is the purpose of the AI Manager?**

The AI Manager selects the AI provider based on the configuration in the `.env` file. It gives the application a common method to generate responses without needing to know the internal implementation of each provider.

**Q5. Why did you use environment variables?**

I used environment variables to keep sensitive information, such as API keys, separate from the application source code. This makes configuration safer and easier to manage.

# **15. Phase 1 final checklist**

**Phase 1 completion tracker**

# **12/12**

Created the InvestIQ project directory structure

Installed Python dependencies

Created and activated the virtual environment

Configured .env and .gitignore

Installed Ollama and llama3.2:1b

Created Gemini API integration

Successfully tested Gemini 3.5 Flash-Lite

Created and tested GeminiProvider

Created and tested OllamaProvider

Created and tested AIManager with both providers

Added AI_PROVIDER configuration to .env

Verified provider switching using the final configurable AI Manager

Mark all as completed

The tracker is editable; the last two items are worth verifying if you haven't already run the configurable version.

# **16. What comes next – Phase 2**

Next phase

# **Financial Data Intelligence**

**The transition from connecting AI models to building an actual stock research application.**

[Wipro vs HCL – A Deep Dive into Q1 FY26 Results](https://images.openai.com/static-rsc-4/PGI5Rn8XOiiNppLPoZhveqr3jUW6NkO1weTGHYulBXCeGgP1jDgvPYJdOsq5fuoV7E4ZdkNuCRrvlyZOLearvSz1w82Q79wkzRvkcJrh-LSSr3WZUq95JtW6bbta7XwuktGVa2ZkM6uxuZTbLd8gpoUKCFamWytH4V9TNzjlo6Q?purpose=inline)

[enrichmoney.in](https://enrichmoney.in/blog-article/wipro-vs-hcl-q1-fy26-results-comparison?utm_source=chatgpt.com)

We will build the financial data foundation before asking AI to analyse companies.

Our planned Phase 2 modules:

| Module                    | What we'll build                                   |
| ------------------------- | -------------------------------------------------- |
| 1. Company identification | Identify Indian listed companies and their symbols |
| 2. Stock data collection  | Retrieve historical stock prices                   |
| 3. Financial statements   | Collect revenue, profit, assets and liabilities    |
| 4. Financial calculations | Calculate important financial ratios using Python  |
| 5. Data validation        | Validate financial inputs and outputs              |
| 6. Financial analysis     | Prepare structured company financial summaries     |

We'll also introduce LangChain and structured outputs at the appropriate stage, rather than adding frameworks before we understand the underlying Python.

**One important rule for Phase 2:** We will distinguish between reported company figures, calculated metrics and AI-generated explanations. Every important financial figure should have a traceable source and reporting period.

## **My recommendation**

Before we start Phase 2, save this recap in your `docs/` folder as:

`PHASE_1_RECAP.md`

It will serve as your technical project documentation and help you explain your work during interviews.

**Next, we'll begin Phase 2 – Module 1: Understanding the Indian Stock Market and identifying NSE/BSE-listed companies.** We'll start from the basics, write the code ourselves, and explain every concept before moving forward.