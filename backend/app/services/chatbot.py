
import json
import re

from backend.app.services.langchain_manager import LangChainManager
from backend.app.services.conversation_memory import ConversationMemory
from backend.app.services.prompt_templates import InvestIQPrompts

from backend.app.financial.stock_symbol_resolver import StockSymbolResolver
from backend.app.financial.ai_interpreter import generate_financial_report


class InvestIQChatbot:
    """
    InvestIQ conversational financial research assistant.

    Supports:
    - General financial questions
    - Company financial research
    - Financial risk analysis
    - Financial ratio explanations
    - Historical performance analysis
    - Dynamic company and stock symbol resolution
    """

    def __init__(self):

        self.ai_manager = LangChainManager()

        self.stock_resolver = StockSymbolResolver()

        self.stock_resolver.load_database()

        self.prompts = InvestIQPrompts()

        # Conversation memory for separate user sessions.
        self.conversation_memory = ConversationMemory(
            max_messages=10
     )

        # Store the currently discussed company per session.
        self.session_companies = {}

    @staticmethod
    def normalize_text(text):

        return re.sub(
            r"[^a-z0-9]",
            "",
            str(text).lower()
        )
    @staticmethod
    def is_follow_up_question(question):
        """
        Identify questions that refer to previous conversation context.
        """

        pattern = (
            r"\b(it|its|they|their|this company|that company|"
            r"the company|what about|how about)\b"
        )

        return bool(
            re.search(pattern, question.lower())
        )

    def extract_company(self, question):
        """
        Find a company name or stock symbol inside a sentence.
        """

        words = question.split()

        words = [
            word.strip(".,?!:;()[]{}\"'")
            for word in words
        ]

        words = [
            word for word in words
            if word
        ]

        max_words = min(len(words), 7)

        for phrase_length in range(max_words, 0, -1):

            for start in range(
                len(words) - phrase_length + 1
            ):

                phrase = " ".join(
                    words[start:start + phrase_length]
                )

                result = self.stock_resolver.resolve(phrase)

                if result.get("success") or result.get("candidates"):

                    return result

        return None

    @staticmethod
    def classify_company_question(question):

        text = question.lower()

        if any(keyword in text for keyword in [
            "risk",
            "risks",
            "weakness",
            "debt concern",
            "financial risk"
        ]):

            return "risk"

        if any(keyword in text for keyword in [
            "ratio",
            "roe",
            "roa",
            "roce",
            "debt to equity",
            "debt-to-equity",
            "current ratio",
            "profit margin",
            "pe ratio",
            "p/e",
            "eps",
            "return on equity"
        ]):

            return "ratio"

        if any(keyword in text for keyword in [
            "historical",
            "history",
            "past performance",
            "revenue growth",
            "profit growth",
            "growth trend",
            "historical performance"
        ]):

            return "historical"

        return "research"

    @staticmethod
    def identify_requested_ratio(question):
        """
        Identify the specific financial ratio requested.
        """

        text = question.lower()

        ratio_options = [

            (
                ["return on equity", "roe"],
                "roe",
                "Return on Equity (ROE)"
            ),

            (
                ["return on capital employed", "roce"],
                "roce",
                "Return on Capital Employed (ROCE)"
            ),

            (
                ["return on assets", "roa"],
                "roa",
                "Return on Assets (ROA)"
            ),

            (
                ["net profit margin"],
                "net_profit_margin",
                "Net Profit Margin"
            ),

            (
                ["operating profit margin"],
                "operating_profit_margin",
                "Operating Profit Margin"
            ),

            (
                ["debt-to-equity", "debt to equity"],
                "debt_to_equity",
                "Debt-to-Equity Ratio"
            ),

            (
                ["revenue growth"],
                "revenue_growth",
                "Revenue Growth"
            ),

            (
                ["pe ratio", "p/e ratio", "price to earnings"],
                "pe_ratio",
                "Price-to-Earnings (P/E) Ratio"
            )
        ]

        for aliases, key, display_name in ratio_options:

            for alias in aliases:

                if alias in text:

                    return key, display_name

        return None, question

    def general_chat(self, question, history=None):
        """
        Answer general financial and educational questions.
        """

        history_context = self.format_conversation_history(
            history or []
        )

        prompt = f"""
You are InvestIQ, an AI financial research and education assistant.

Answer the user's financial or educational question clearly.

Rules:
- Use simple language.
- Explain technical terms when necessary.
- Do not invent financial figures.
- Do not guarantee investment returns.
- Do not provide personalised investment advice.
- If information is uncertain, explain the limitation.
- Use previous conversation context only when relevant.

{history_context}

User question:
{question}
"""

        return self.ai_manager.generate_response(prompt)

    def format_conversation_history(self, history):
        """
        Convert conversation history into prompt-friendly text.
        """

        if not history:
            return ""

        formatted_history = []

        for message in history:

            role = message["role"].capitalize()
            content = message["content"]

            formatted_history.append(
                f"{role}: {content}"
            )

        return (
            "\nPrevious conversation:\n"
            + "\n".join(formatted_history)
            + "\n\nUse this context when relevant. "
              "Do not assume every new question is about "
              "the previously discussed company.\n\n"
        )

    def company_analysis(
        self,
        question,
        company_result,
        history=None
    ):
        """
        Generate company research or specialised analysis.
        """

        if not company_result.get("success"):

            candidates = company_result.get(
                "candidates",
                []
            )

            if candidates:

                response = (
                    company_result.get("message", "")
                    + "\n\nPlease choose one of these companies:\n"
                )

                for index, candidate in enumerate(
                    candidates,
                    start=1
                ):

                    response += (
                        f"{index}. "
                        f"{candidate['company_name']} "
                        f"({candidate['symbol']})\n"
                    )

                return response

            return company_result.get(
                "message",
                "Company could not be identified."
            )

        symbol = company_result["symbol"]

        company_name = company_result["company_name"]

        question_type = self.classify_company_question(
            question
        )

        # Generate financial research using Phase 2.
        report_result = generate_financial_report(symbol)

        if not report_result.get("success"):

            return (
                f"Could not generate financial research for "
                f"{company_name} ({symbol}).\n\n"
                + report_result.get(
                    "message",
                    "Unknown financial research error."
                )
            )

        financial_report = report_result.get(
            "report",
            ""
        )

        if not financial_report:

            return (
                "The financial research engine returned "
                "an empty report."
            )

        # General company research.
        if question_type == "research":

            return financial_report

        # Financial risk analysis.
        if question_type == "risk":

            prompt_template = self.prompts.risk_analysis()

            formatted_prompt = prompt_template.format(
                company_name=company_name,
                financial_data=financial_report,
                financial_ratios=financial_report,
                historical_data=financial_report
            )

        # Historical performance analysis.
        elif question_type == "historical":

            prompt_template = self.prompts.historical_analysis()

            formatted_prompt = prompt_template.format(
                company_name=company_name,
                historical_data=financial_report
            )

        # Financial ratio explanation using actual calculated values.
        elif question_type == "ratio":

            ratio_data = report_result.get(
                "financial_ratios",
                {}
            )

            ratio_key, ratio_name = (
                self.identify_requested_ratio(question)
            )

            if ratio_key is None:

                ratio_value = "Not Available"

            else:

                ratio_value = ratio_data.get(
                    ratio_key,
                    "Not Available"
                )

                if ratio_value is None:
                    ratio_value = "Not Available"

            ratio_context = json.dumps(
                ratio_data,
                indent=2,
                ensure_ascii=False
            )

            prompt_template = self.prompts.ratio_explanation()

            formatted_prompt = prompt_template.format(
                company_name=company_name,
                ratio_name=ratio_name,
                ratio_value=ratio_value,
                ratio_context=ratio_context
            )

        else:

            return financial_report

        history_context = self.format_conversation_history(
            history or []
        )

        formatted_prompt = (
            history_context + formatted_prompt
        )

        return self.ai_manager.generate_response(
            formatted_prompt
        )

    def chat(self, question, session_id="default"):
        """
        Main chatbot entry point with conversation memory.
        """

        if not isinstance(question, str) or not question.strip():

            return "Please enter a question."

        question = question.strip()

        try:

            # Retrieve this session's conversation history.
            history = self.conversation_memory.get_history(
                session_id
            )

            # Try to identify a company in the current question.
            company_result = self.extract_company(
                question
            )

            # Explicitly identified company.
            if company_result and company_result.get("success"):

                self.session_companies[session_id] = {
                    "success": True,
                    "company_name": company_result["company_name"],
                    "symbol": company_result["symbol"]
                }

            # Reuse the previous company only for follow-up questions.
            elif (
                not company_result
                and self.is_follow_up_question(question)
                and session_id in self.session_companies
            ):

                company_result = self.session_companies[
                    session_id
                ]

            # Company-related question.
            if company_result:

                response = self.company_analysis(
                    question,
                    company_result,
                    history
                )

            # General financial or educational question.
            else:

                response = self.general_chat(
                    question,
                    history
                )

            # Store the completed exchange.
            if isinstance(response, str) and response.strip():

                self.conversation_memory.add_exchange(
                    session_id,
                    question,
                    response
                )

            return response

        except Exception as error:

            return (
                "InvestIQ encountered an error while "
                f"processing your question:\n{error}"
            )
