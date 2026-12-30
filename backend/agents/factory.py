from backend.agents.compliance import ComplianceAgent
from backend.agents.data_analyst import DataAnalystAgent
from backend.agents.report import ReportAgent
from backend.agents.research import ResearchAgent
from backend.agents.schemas import AgentName

AGENT_CLASSES = {
    AgentName.RESEARCH: ResearchAgent,
    AgentName.DATA_ANALYST: DataAnalystAgent,
    AgentName.COMPLIANCE: ComplianceAgent,
    AgentName.REPORT: ReportAgent,
}


def create_agent(
    name: AgentName,
    gateway=None,
    registry=None,
):
    agent_class = AGENT_CLASSES[name]

    if name == AgentName.REPORT:
        return agent_class(registry=registry)

    return agent_class(
        gateway=gateway,
        registry=registry,
    )
