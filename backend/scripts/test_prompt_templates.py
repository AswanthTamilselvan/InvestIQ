
from backend.app.services.prompt_templates import InvestIQPrompts


def main():

    print("\n========== INVESTIQ PROMPT TEMPLATE TEST ==========")

    try:

        prompt_template = InvestIQPrompts.company_analysis()

        formatted_prompt = prompt_template.format_messages(
            company_name="Reliance Industries",
            symbol="RELIANCE.NS",
            financial_data="Revenue: ₹9,00,000 crore",
            financial_ratios="Net Profit Margin: 8%",
            historical_data="Revenue has increased over the available periods.",
            validation_status="VALID"
        )

        print("\nGENERATED PROMPT:\n")

        for message in formatted_prompt:

            print(f"{message.type.upper()}:")
            print(message.content)
            print()

        print("TEST PASSED!")

    except Exception as error:

        print("\nTEST FAILED!")
        print(error)


if __name__ == "__main__":
    main()
