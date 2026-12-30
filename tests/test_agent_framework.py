import pytest
from backend.tools.schemas import (
    InspectSchemaInput,
    SearchDocumentsInput,
)
from pydantic import ValidationError

from backend.agents.context import (
    ExecutionContext,
    ToolBudgetExceededError,
)
from backend.agents.permissions import (
    ToolPermissionError,
    check_permission,
    get_allowed_tools,
)
from backend.agents.schemas import (
    AgentName,
    AgentResult,
    ToolCall,
    ToolName,
)
from backend.intelligence.budget import (
    BudgetExceededError,
    WorkflowBudget,
)
from backend.security.sql import UnsafeSQLError
from backend.tools.registry import (
    ToolDefinition,
    ToolRegistry,
    get_tool_registry,
)


def test_context_creation():
    context = ExecutionContext(question="Test")

    assert context.tool_calls == 0
    assert context.remaining_tool_calls == 5


def test_tool_reservation():
    context = ExecutionContext(question="Test")

    assert context.reserve_tool_call() == 1
    assert context.remaining_tool_calls == 4


def test_tool_budget_exhausted():
    context = ExecutionContext(
        question="Test",
        max_tool_calls=2,
    )

    context.reserve_tool_call()
    context.reserve_tool_call()

    with pytest.raises(ToolBudgetExceededError):
        context.reserve_tool_call()


def test_invalid_tool_limit():
    with pytest.raises(ValueError):
        ExecutionContext(
            question="Test",
            max_tool_calls=6,
        )


def test_workflow_deadline():
    context = ExecutionContext(
        question="Test",
        budget=WorkflowBudget(
            max_requests=6,
            max_tokens=12000,
            max_seconds=0,
        ),
    )

    with pytest.raises(BudgetExceededError):
        context.reserve_tool_call()


def test_context_snapshot():
    context = ExecutionContext(question="Test")
    context.reserve_tool_call()

    snapshot = context.snapshot()

    assert snapshot["tool_calls"] == 1
    assert snapshot["remaining_tool_calls"] == 4


def test_shared_results():
    context = ExecutionContext(question="Test")

    context.add_result(
        AgentResult(
            agent=AgentName.RESEARCH,
            answer="Research complete",
        )
    )

    assert len(context.results) == 1


def test_research_permissions():
    allowed = get_allowed_tools(AgentName.RESEARCH)

    assert ToolName.SEARCH_DOCUMENTS in allowed
    assert ToolName.EXECUTE_READONLY_SQL not in allowed


def test_analyst_permissions():
    allowed = get_allowed_tools(AgentName.DATA_ANALYST)

    assert ToolName.EXECUTE_READONLY_SQL in allowed
    assert ToolName.GENERATE_REPORT not in allowed


def test_compliance_permissions():
    allowed = get_allowed_tools(AgentName.COMPLIANCE)

    assert ToolName.SEARCH_DOCUMENTS in allowed
    assert ToolName.EXECUTE_READONLY_SQL in allowed


def test_report_permissions():
    allowed = get_allowed_tools(AgentName.REPORT)

    assert allowed == {ToolName.GENERATE_REPORT}


def test_permission_denied():
    with pytest.raises(ToolPermissionError):
        check_permission(
            AgentName.RESEARCH,
            ToolName.EXECUTE_READONLY_SQL,
        )


def test_registry_tool_count():
    assert len(get_tool_registry().tools) == 7


def test_registry_descriptions():
    descriptions = get_tool_registry().describe(AgentName.RESEARCH)

    assert len(descriptions) == 2

    assert all("parameters" in item for item in descriptions)


def test_duplicate_registration():
    registry = ToolRegistry()

    definition = ToolDefinition(
        name=ToolName.INSPECT_DATABASE_SCHEMA,
        description="Test",
        input_model=InspectSchemaInput,
        handler=lambda arguments: {},
    )

    registry.register(definition)

    with pytest.raises(ValueError):
        registry.register(definition)


def test_unknown_tool():
    registry = ToolRegistry()

    with pytest.raises(LookupError):
        registry.get(ToolName.SEARCH_DOCUMENTS)


def test_invalid_search_limit():
    with pytest.raises(ValidationError):
        SearchDocumentsInput(
            query="Test",
            top_k=100,
        )


def test_extra_arguments_rejected():
    with pytest.raises(ValidationError):
        SearchDocumentsInput(
            query="Test",
            unexpected=True,
        )


def test_schema_tool_execution(client):
    context = ExecutionContext(question="Inspect schema")

    result = get_tool_registry().execute(
        AgentName.DATA_ANALYST,
        ToolCall(
            tool=ToolName.INSPECT_DATABASE_SCHEMA,
        ),
        context,
    )

    assert len(result) == 6
    assert context.tool_calls == 1
    assert context.traces[0].status == "completed"


def test_sql_tool_execution(client):
    context = ExecutionContext(question="Count customers")

    result = get_tool_registry().execute(
        AgentName.DATA_ANALYST,
        ToolCall(
            tool=ToolName.EXECUTE_READONLY_SQL,
            arguments={
                "sql": "SELECT COUNT(*) FROM customers",
            },
        ),
        context,
    )

    assert result["rows"] == [[300]]


def test_unsafe_sql_tool(client):
    context = ExecutionContext(question="Delete records")

    with pytest.raises(UnsafeSQLError):
        get_tool_registry().execute(
            AgentName.DATA_ANALYST,
            ToolCall(
                tool=ToolName.EXECUTE_READONLY_SQL,
                arguments={
                    "sql": "DELETE FROM customers",
                },
            ),
            context,
        )

    assert context.traces[0].status == "failed"


def test_denied_tool_trace():
    context = ExecutionContext(question="Unauthorized")

    with pytest.raises(ToolPermissionError):
        get_tool_registry().execute(
            AgentName.RESEARCH,
            ToolCall(
                tool=ToolName.EXECUTE_READONLY_SQL,
                arguments={
                    "sql": "SELECT * FROM customers",
                },
            ),
            context,
        )

    assert context.tool_calls == 1
    assert context.traces[0].status == "failed"


def test_invalid_arguments_trace():
    context = ExecutionContext(question="Test")

    with pytest.raises(ValidationError):
        get_tool_registry().execute(
            AgentName.RESEARCH,
            ToolCall(
                tool=ToolName.SEARCH_DOCUMENTS,
                arguments={},
            ),
            context,
        )

    assert context.traces[0].status == "failed"


def test_statistics_tool():
    context = ExecutionContext(question="Statistics")

    result = get_tool_registry().execute(
        AgentName.DATA_ANALYST,
        ToolCall(
            tool=ToolName.CALCULATE_STATISTICS,
            arguments={
                "columns": ["amount"],
                "rows": [[10], [20], [30]],
            },
        ),
        context,
    )

    assert result["amount"]["mean"] == 20


def test_invalid_statistics_rows():
    context = ExecutionContext(question="Statistics")

    with pytest.raises(ValueError):
        get_tool_registry().execute(
            AgentName.DATA_ANALYST,
            ToolCall(
                tool=ToolName.CALCULATE_STATISTICS,
                arguments={
                    "columns": ["amount"],
                    "rows": [[10, 20]],
                },
            ),
            context,
        )


def test_chart_tool():
    context = ExecutionContext(question="Chart")

    result = get_tool_registry().execute(
        AgentName.DATA_ANALYST,
        ToolCall(
            tool=ToolName.GENERATE_CHART,
            arguments={
                "columns": ["department", "amount"],
                "rows": [
                    ["Finance", 100],
                    ["Risk", 200],
                ],
            },
        ),
        context,
    )

    assert result["chart"]["type"] == "bar"


def test_report_tool(client):
    context = ExecutionContext(question="Create report")

    result = get_tool_registry().execute(
        AgentName.REPORT,
        ToolCall(
            tool=ToolName.GENERATE_REPORT,
            arguments={
                "title": "Financial Summary",
                "content": "Financial analysis completed.",
            },
        ),
        context,
    )

    assert result["format"] == "markdown"
    assert result["size_bytes"] > 0


def test_shared_tool_budget(client):
    context = ExecutionContext(
        question="Multi-agent workflow",
        max_tool_calls=2,
    )

    registry = get_tool_registry()

    for agent in [
        AgentName.DATA_ANALYST,
        AgentName.COMPLIANCE,
    ]:
        registry.execute(
            agent,
            ToolCall(
                tool=ToolName.INSPECT_DATABASE_SCHEMA,
            ),
            context,
        )

    with pytest.raises(ToolBudgetExceededError):
        registry.execute(
            AgentName.DATA_ANALYST,
            ToolCall(
                tool=ToolName.INSPECT_DATABASE_SCHEMA,
            ),
            context,
        )

    assert len(context.traces) == 2
