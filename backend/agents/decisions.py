from typing import Literal

from pydantic import BaseModel, Field, model_validator

from backend.agents.schemas import ToolCall
from backend.intelligence.rag_schemas import EvidenceReference


class AgentDecision(BaseModel):
    action: Literal["tool_call", "final"]
    tool_call: ToolCall | None = None
    answer: str = Field(default="", max_length=10000)
    citations: list[EvidenceReference] = Field(
        default_factory=list,
        max_length=10,
    )
    insufficient_evidence: bool = False

    @model_validator(mode="after")
    def validate_action(self):
        if self.action == "tool_call" and self.tool_call is None:
            raise ValueError("Tool call is required")

        if self.action == "final":
            if not self.answer.strip():
                raise ValueError("Final answer is required")

            if self.tool_call is not None:
                raise ValueError("Final answer cannot contain a tool call")

        return self
