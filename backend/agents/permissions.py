from backend.agents.schemas import (
    AgentName,
    ToolName,
)


class ToolPermissionError(PermissionError):
    pass


AGENT_PERMISSIONS = {
    AgentName.RESEARCH: frozenset(
        {
            ToolName.SEARCH_DOCUMENTS,
            ToolName.RETRIEVE_DOCUMENT,
        }
    ),
    AgentName.DATA_ANALYST: frozenset(
        {
            ToolName.INSPECT_DATABASE_SCHEMA,
            ToolName.EXECUTE_READONLY_SQL,
            ToolName.CALCULATE_STATISTICS,
            ToolName.GENERATE_CHART,
        }
    ),
    AgentName.COMPLIANCE: frozenset(
        {
            ToolName.SEARCH_DOCUMENTS,
            ToolName.RETRIEVE_DOCUMENT,
            ToolName.INSPECT_DATABASE_SCHEMA,
            ToolName.EXECUTE_READONLY_SQL,
        }
    ),
    AgentName.REPORT: frozenset(
        {
            ToolName.GENERATE_REPORT,
        }
    ),
}


def get_allowed_tools(
    agent: AgentName,
) -> frozenset[ToolName]:
    return AGENT_PERMISSIONS.get(
        agent,
        frozenset(),
    )


def check_permission(
    agent: AgentName,
    tool: ToolName,
):
    if tool not in get_allowed_tools(agent):
        raise ToolPermissionError(f"Agent {agent.value} cannot execute {tool.value}")
