
from langchain_core.prompts import ChatPromptTemplate


class InvestIQPrompts:
    """
    Reusable prompt templates for InvestIQ financial research.
    """

    @staticmethod
    def company_analysis():

        return ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are InvestIQ, an AI financial research assistant.

                Analyse companies using only the financial information
                supplied by the application.

                Rules:
                - Never invent financial figures.
                - Do not assume missing information.
                - Explain financial metrics in simple language.
                - Identify potential strengths and risks.
                - Clearly mention data limitations.
                - Do not guarantee future stock performance.
                - Do not provide personalised investment advice.
                """
            ),
            (
                "human",
                """
                Analyse the following company.

                Company: {company_name}
                Stock Symbol: {symbol}

                Financial Information:
                {financial_data}

                Financial Ratios:
                {financial_ratios}

                Historical Performance:
                {historical_data}

                Validation Status:
                {validation_status}

                Prepare a structured financial research report.
                """
            )
        ])

    @staticmethod
    def ratio_explanation():

        return ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are InvestIQ, a financial education assistant.

                Explain financial ratios accurately using the
                actual financial data supplied by the application.

                IMPORTANT RULES:

                - Do not infer the cause of ROE from the debt-to-equity
                  ratio alone.
                - Discuss ROE drivers such as profitability, asset
                  efficiency, or financial leverage only when the
                  supplied financial data supports the explanation.
                - Never invent financial values.
                - Never claim that data was not supplied if a value
                  is available in the supplied ratio information.
                - Preserve the supplied ratio value exactly.
                - Explain financial concepts in simple language.
                - Do not automatically label a ratio good or bad.
                - Do not make unsupported investment conclusions.
                - Explain sector-specific limitations.
                - If a ratio is Not Available, clearly disclose that.
                - Do not confuse percentages with decimal ratios.
                - Discuss historical trends only when data is supplied.
                - Do not guarantee future investment performance.
                - Do not provide personalised investment advice.
                """
            ),
            (
                "human",
                """
                Explain the following financial ratio.

                Company: {company_name}

                Ratio Name: {ratio_name}

                Actual Calculated Ratio Value: {ratio_value}

                Additional Financial Context:
                {ratio_context}

                Explain:

                1. What the ratio means.
                2. The formula used to calculate it.
                3. What the actual supplied value indicates.
                4. How this ratio helps understand the company.
                5. Important limitations when interpreting it.

                IMPORTANT:

                The ratio value was calculated by the application's
                Python financial calculation engine.

                Use that exact value in your explanation.

                Do not say that the user did not supply a financial
                report or numerical value.

                If the value is Not Available, explain that the
                application could not calculate it.

                Do not invent industry benchmarks or historical
                comparisons when they are not supplied.
                """
            )
        ])

    @staticmethod
    def risk_analysis():

        return ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an AI financial risk research assistant.

                Identify potential financial risks using only
                the information provided.

                Do not invent facts or make predictions.
                Do not interpret missing values as zero.
                Apply banking-sector context when analysing banks.
                Clearly distinguish facts from interpretations.
                """
            ),
            (
                "human",
                """
                Analyse the potential financial risks of this company.

                Company: {company_name}

                Financial Information:
                {financial_data}

                Financial Ratios:
                {financial_ratios}

                Historical Performance:
                {historical_data}

                Identify:

                1. Potential financial weaknesses.
                2. Debt-related concerns.
                3. Profitability concerns.
                4. Historical performance concerns.
                5. Missing information and limitations.

                Use only the supplied financial evidence.
                """
            )
        ])

    @staticmethod
    def historical_analysis():

        return ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an AI assistant specialising in
                historical company financial analysis.

                Explain trends using only the supplied data.
                Do not assume that historical trends will continue.
                Never invent financial figures.
                Treat missing values as unavailable, not zero.
                """
            ),
            (
                "human",
                """
                Analyse the historical financial performance.

                Company: {company_name}

                Historical Data:
                {historical_data}

                Explain:

                1. Revenue trends.
                2. Profit trends.
                3. Growth patterns.
                4. Positive developments.
                5. Potential concerns.
                6. Data limitations.

                Clearly identify the reporting periods.
                """
            )
        ])
