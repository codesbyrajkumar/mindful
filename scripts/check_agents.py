import json

from backend.agents.context import ExecutionContext
from backend.agents.factory import create_agent
from backend.agents.schemas import AgentName

CASES = [
    (
        AgentName.RESEARCH,
        "What expenses require supporting receipts and department head approval?",
    ),
    (
        AgentName.DATA_ANALYST,
        "How many customers are in the business database?",
    ),
    (
        AgentName.COMPLIANCE,
        "Check the expense receipt policy and count "
        "expenses exceeding its threshold with missing receipts.",
    ),
]


def main():
    for name, question in CASES:
        print(f"\n========== {name.value.upper()} ==========")

        context = ExecutionContext(question=question)

        agent = create_agent(name)

        result = agent.run(
            context,
            tool_limit=4,
        )

        context.add_result(result)

        print(f"Question: {question}")
        print(f"Status: {result.status}")
        print(f"Answer: {result.answer}")
        print(f"Error: {result.data.get('error', 'None')}")

        print("\nSQL findings:")

        print(
            json.dumps(
                result.data.get("execute_readonly_sql", {}),
                indent=2,
            )
        )

        print("\nCitations:")

        print(
            json.dumps(
                result.citations,
                indent=2,
            )
        )

        print("\nExecution traces:")

        for trace in context.traces:
            print(
                f"{trace.step} | "
                f"{trace.tool.value} | "
                f"{trace.status} | "
                f"{trace.latency_ms:.2f} ms"
            )
            if trace.error:
                print(f"Error: {trace.error}")
                print(f"Arguments: {trace.arguments}")

        if result.status == "completed" and context.remaining_tool_calls > 0:
            report = create_agent(AgentName.REPORT).run(context)

            print("\nReport:")
            print(
                json.dumps(
                    report.data,
                    indent=2,
                )
            )

        print("\nWorkflow usage:")

        print(
            json.dumps(
                context.snapshot(),
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
