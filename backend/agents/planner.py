from pydantic import BaseModel, Field

from backend.agents.router import (
    COMPLIANCE_TERMS,
    RESEARCH_TERMS,
    Intent,
    matches,
)
from backend.agents.schemas import AgentName


class WorkflowStep(BaseModel):
    agent: AgentName
    tool_limit: int = Field(ge=0, le=5)


class WorkflowPlan(BaseModel):
    intent: Intent
    steps: list[WorkflowStep]

    @property
    def total_tool_limit(self) -> int:
        return sum(step.tool_limit for step in self.steps)


def build_plan(
    question: str,
    intent: Intent,
    max_tool_calls: int = 5,
) -> WorkflowPlan:
    if not 1 <= max_tool_calls <= 5:
        raise ValueError("Invalid workflow tool limit")

    text = question.lower()

    if intent == Intent.RESEARCH:
        allocations = [
            (AgentName.RESEARCH, 2),
        ]

    elif intent == Intent.ANALYTICS:
        allocations = [
            (AgentName.DATA_ANALYST, 3),
        ]

    elif intent == Intent.COMPLIANCE:
        allocations = [
            (AgentName.COMPLIANCE, 4),
        ]

    elif intent == Intent.MULTI_AGENT:
        allocations = [
            (AgentName.RESEARCH, 1),
            (AgentName.DATA_ANALYST, 2),
        ]

    elif matches(text, COMPLIANCE_TERMS):
        allocations = [
            (AgentName.COMPLIANCE, 3),
            (AgentName.REPORT, 1),
        ]

    elif matches(text, RESEARCH_TERMS):
        allocations = [
            (AgentName.RESEARCH, 2),
            (AgentName.REPORT, 1),
        ]

    else:
        allocations = [
            (AgentName.DATA_ANALYST, 2),
            (AgentName.REPORT, 1),
        ]

    remaining = max_tool_calls
    steps = []

    for agent, requested in allocations:
        if remaining <= 0:
            break

        allocation = min(
            requested,
            remaining,
        )

        steps.append(
            WorkflowStep(
                agent=agent,
                tool_limit=allocation,
            )
        )

        remaining -= allocation

    return WorkflowPlan(
        intent=intent,
        steps=steps,
    )
