from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class AgentName(StrEnum):
    RESEARCH = "research"
    DATA_ANALYST = "data_analyst"
    COMPLIANCE = "compliance"
    REPORT = "report"


class ToolName(StrEnum):
    SEARCH_DOCUMENTS = "search_documents"
    RETRIEVE_DOCUMENT = "retrieve_document"
    INSPECT_DATABASE_SCHEMA = "inspect_database_schema"
    EXECUTE_READONLY_SQL = "execute_readonly_sql"
    CALCULATE_STATISTICS = "calculate_statistics"
    GENERATE_CHART = "generate_chart"
    GENERATE_REPORT = "generate_report"


class ToolCall(BaseModel):
    tool: ToolName
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolTrace(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    step: int
    agent: AgentName
    tool: ToolName
    arguments: dict[str, Any]
    result: Any = None
    status: str
    latency_ms: float = 0
    error: str | None = None


class AgentResult(BaseModel):
    agent: AgentName
    answer: str
    status: str = "completed"
    citations: list[dict] = Field(default_factory=list)
    data: dict[str, Any] = Field(default_factory=dict)


class WorkflowRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    agent: AgentName | None = None
    conversation_id: str | None = None


class WorkflowResponse(BaseModel):
    execution_id: str
    question: str
    intent: str
    agents: list[AgentName]
    status: str
    answer: str
    results: list[AgentResult] = Field(default_factory=list)
    traces: list[ToolTrace] = Field(default_factory=list)
    usage: dict = Field(default_factory=dict)
    latency_ms: float = 0
