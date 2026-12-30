import json

from backend.agents.orchestrator import get_orchestrator
from backend.agents.schemas import WorkflowRequest

QUESTIONS = [
    "Explain the expense reimbursement policy.",
    "How many customers are in the database?",
    "Generate a report on expense receipt compliance "
    "and count missing receipts above the policy threshold.",
]


def main():
    orchestrator = get_orchestrator()

    completed = 0

    for index, question in enumerate(
        QUESTIONS,
        start=1,
    ):
        print(f"\n========== WORKFLOW {index} ==========")

        response = orchestrator.run(
            WorkflowRequest(
                question=question,
            )
        )

        print(f"Question: {question}")
        print(f"Intent: {response.intent}")
        print(f"Status: {response.status}")
        print(f"Agents: {[agent.value for agent in response.agents]}")

        print(f"\nAnswer:\n{response.answer}")

        print("\nAgent results:")

        for result in response.results:
            print(f"{result.agent.value}: {result.status}")

            if result.data.get("error"):
                print(f"Error: {result.data['error']}")

            if result.data.get("report"):
                print(
                    json.dumps(
                        result.data["report"],
                        indent=2,
                    )
                )

        print("\nExecution traces:")

        for trace in response.traces:
            print(
                f"{trace.step} | "
                f"{trace.agent.value} | "
                f"{trace.tool.value} | "
                f"{trace.status} | "
                f"{trace.latency_ms:.2f} ms"
            )

            if trace.error:
                print(f"Error: {trace.error}")

        print("\nUsage:")

        print(
            json.dumps(
                response.usage,
                indent=2,
            )
        )

        assert response.usage["tool_calls"] <= 5
        assert response.usage["requests"] <= 6

        if response.status == "completed":
            completed += 1

    print("\n========== SUMMARY ==========")

    print(f"Workflows: {len(QUESTIONS)}")
    print(f"Completed: {completed}")

    print(f"Completion rate: {completed / len(QUESTIONS):.2%}")


if __name__ == "__main__":
    main()
