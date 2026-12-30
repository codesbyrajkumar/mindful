from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from time import perf_counter
from typing import Any

from pydantic import BaseModel

from backend.agents.context import ExecutionContext
from backend.agents.permissions import (
    check_permission,
    get_allowed_tools,
)
from backend.agents.schemas import (
    AgentName,
    ToolCall,
    ToolName,
    ToolTrace,
)
from backend.tools.analytics import (
    chart_tool,
    execute_sql,
    inspect_schema,
    statistics_tool,
)
from backend.tools.documents import (
    retrieve_document,
    search_documents,
)
from backend.tools.reports import generate_report
from backend.tools.schemas import (
    ChartInput,
    ExecuteSQLInput,
    GenerateReportInput,
    InspectSchemaInput,
    RetrieveDocumentInput,
    SearchDocumentsInput,
    StatisticsInput,
)


@dataclass(frozen=True)
class ToolDefinition:
    name: ToolName
    description: str
    input_model: type[BaseModel]
    handler: Callable[..., Any]


class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, definition: ToolDefinition):
        if definition.name in self.tools:
            raise ValueError("Tool already registered")

        self.tools[definition.name] = definition

    def get(self, name: ToolName) -> ToolDefinition:
        if name not in self.tools:
            raise LookupError("Unknown tool")

        return self.tools[name]

    def describe(self, agent: AgentName) -> list[dict]:
        allowed = get_allowed_tools(agent)

        return [
            {
                "name": definition.name.value,
                "description": definition.description,
                "parameters": (definition.input_model.model_json_schema()),
            }
            for definition in self.tools.values()
            if definition.name in allowed
        ]

    def execute(
        self,
        agent: AgentName,
        call: ToolCall,
        context: ExecutionContext,
    ) -> Any:
        step = context.reserve_tool_call()
        started = perf_counter()

        trace = ToolTrace(
            step=step,
            agent=agent,
            tool=call.tool,
            arguments=call.arguments,
            status="running",
        )

        try:
            check_permission(agent, call.tool)

            definition = self.get(call.tool)

            arguments = definition.input_model.model_validate(call.arguments)

            context.check_deadline()

            result = definition.handler(arguments)

            context.check_deadline()

            trace.result = result
            trace.status = "completed"

            return result

        except Exception as exc:
            trace.status = "failed"
            trace.error = type(exc).__name__
            raise

        finally:
            trace.latency_ms = (perf_counter() - started) * 1000

            context.add_trace(trace)


@lru_cache
def get_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()

    definitions = [
        ToolDefinition(
            ToolName.SEARCH_DOCUMENTS,
            "Search indexed documents using hybrid retrieval",
            SearchDocumentsInput,
            search_documents,
        ),
        ToolDefinition(
            ToolName.RETRIEVE_DOCUMENT,
            "Retrieve chunks from a specific document",
            RetrieveDocumentInput,
            retrieve_document,
        ),
        ToolDefinition(
            ToolName.INSPECT_DATABASE_SCHEMA,
            "Inspect authorized business database tables",
            InspectSchemaInput,
            inspect_schema,
        ),
        ToolDefinition(
            ToolName.EXECUTE_READONLY_SQL,
            "Execute validated read-only SQLite queries",
            ExecuteSQLInput,
            execute_sql,
        ),
        ToolDefinition(
            ToolName.CALCULATE_STATISTICS,
            "Calculate descriptive statistics from rows",
            StatisticsInput,
            statistics_tool,
        ),
        ToolDefinition(
            ToolName.GENERATE_CHART,
            "Generate chart-ready structured data",
            ChartInput,
            chart_tool,
        ),
        ToolDefinition(
            ToolName.GENERATE_REPORT,
            "Create and persist a Markdown report",
            GenerateReportInput,
            generate_report,
        ),
    ]

    for definition in definitions:
        registry.register(definition)

    return registry
