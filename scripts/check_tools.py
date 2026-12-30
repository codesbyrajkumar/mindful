import json

from backend.agents.context import ExecutionContext
from backend.agents.permissions import ToolPermissionError
from backend.agents.schemas import AgentName, ToolCall, ToolName
from backend.tools.registry import get_tool_registry


def main():
    registry = get_tool_registry()

    context = ExecutionContext(question="Verify multi-agent tool framework")

    print("========== TOOL REGISTRY ==========")

    for agent in AgentName:
        tools = registry.describe(agent)

        print(f"{agent.value}: {[tool['name'] for tool in tools]}")

    print("\n========== RESEARCH AGENT ==========")

    research = registry.execute(
        AgentName.RESEARCH,
        ToolCall(
            tool=ToolName.SEARCH_DOCUMENTS,
            arguments={
                "query": "Expense receipt requirements",
                "top_k": 2,
            },
        ),
        context,
    )

    print(json.dumps(research, indent=2))

    print("\n========== DATA ANALYST ==========")

    result = registry.execute(
        AgentName.DATA_ANALYST,
        ToolCall(
            tool=ToolName.EXECUTE_READONLY_SQL,
            arguments={"sql": ("SELECT COUNT(*) AS total FROM customers")},
        ),
        context,
    )

    print(json.dumps(result, indent=2))

    print("\n========== COMPLIANCE AGENT ==========")

    compliance = registry.execute(
        AgentName.COMPLIANCE,
        ToolCall(
            tool=ToolName.EXECUTE_READONLY_SQL,
            arguments={
                "sql": (
                    "SELECT COUNT(*) AS potential_violations "
                    "FROM expenses "
                    "WHERE amount_paise > 50000 "
                    "AND receipt_available = 0"
                )
            },
        ),
        context,
    )

    print(json.dumps(compliance, indent=2))

    print("\n========== PERMISSION CHECK ==========")

    try:
        registry.execute(
            AgentName.RESEARCH,
            ToolCall(
                tool=ToolName.EXECUTE_READONLY_SQL,
                arguments={
                    "sql": "SELECT * FROM customers",
                },
            ),
            context,
        )

    except ToolPermissionError:
        print("Unauthorized tool call rejected: PASS")

    else:
        raise RuntimeError("Permission check failed")

    print("\n========== REPORT AGENT ==========")

    report = registry.execute(
        AgentName.REPORT,
        ToolCall(
            tool=ToolName.GENERATE_REPORT,
            arguments={
                "title": "Mindful Framework Verification",
                "content": (
                    f"Customer count: {result['rows'][0][0]}\n\n"
                    "Potential missing-receipt violations: "
                    f"{compliance['rows'][0][0]}"
                ),
            },
        ),
        context,
    )

    print(json.dumps(report, indent=2))

    print("\n========== EXECUTION TRACES ==========")

    for trace in context.traces:
        print(
            f"Step {trace.step} | "
            f"{trace.agent.value} | "
            f"{trace.tool.value} | "
            f"{trace.status} | "
            f"{trace.latency_ms:.2f} ms"
        )

    print("\n========== WORKFLOW BUDGET ==========")

    print(json.dumps(context.snapshot(), indent=2))

    assert research["count"] > 0
    assert result["rows"] == [[300]]
    assert context.tool_calls == 5
    assert context.remaining_tool_calls == 0

    print("\nFramework verification: PASS")


if __name__ == "__main__":
    main()
