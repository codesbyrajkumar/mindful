from backend.agents.base import BaseAgent
from backend.agents.schemas import AgentName


class ComplianceAgent(BaseAgent):
    name = AgentName.COMPLIANCE
