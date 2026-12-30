from backend.agents.base import BaseAgent
from backend.agents.schemas import AgentName


class ResearchAgent(BaseAgent):
    name = AgentName.RESEARCH
