import json

from backend.intelligence.budget import WorkflowBudget
from backend.intelligence.gateway import (
    AIGateway,
    get_gateway,
)
from backend.intelligence.schemas import AIRequest


def main():
    gateway = get_gateway()

    request = AIRequest(
        system_prompt=(
            "You are a financial intelligence assistant. "
            "Return only a valid JSON object."
        ),
        user_prompt=(
            "A company has revenue of INR 125 million "
            "and expenses of INR 87 million. "
            "Return revenue, expenses, operating_profit "
            "and operating_margin_percent as numeric JSON fields. "
            "Express all monetary amounts in full INR rupees, "
            "not in millions. Express margin as a percentage."
        ),
        temperature=0,
        max_output_tokens=1024,
        json_mode=True,
    )

    print("========== MINDFUL AI GATEWAY ==========")

    passed = 0

    for provider in gateway.providers:
        budget = WorkflowBudget.from_settings()

        result = AIGateway(providers=[provider]).generate(request, budget)

        response = result.response
        parsed = json.loads(response.text)

        print(f"\nProvider: {response.provider}")
        print("Model:", response.model)
        print("Response:", json.dumps(parsed, indent=2))
        print(f"Latency: {response.latency_ms:.2f} ms")
        print("Input tokens:", response.input_tokens)
        print("Output tokens:", response.output_tokens)
        print("Budget:", budget.snapshot())

        valid = (
            parsed.get("revenue") == 125_000_000
            and parsed.get("expenses") == 87_000_000
            and parsed.get("operating_profit") == 38_000_000
            and abs(parsed.get("operating_margin_percent", 0) - 30.4) < 0.01
        )

        print("Verification:", "PASS" if valid else "FAIL")

        passed += int(valid)

    print("\n========== SUMMARY ==========")
    print(f"Structured response verification: {passed}/2")

    return 0 if passed == 2 else 1


if __name__ == "__main__":
    raise SystemExit(main())
