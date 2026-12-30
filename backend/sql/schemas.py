from typing import Any

from pydantic import BaseModel, Field


class SQLRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000,
    )


class DirectSQLRequest(BaseModel):
    sql: str = Field(
        min_length=1,
        max_length=12000,
    )


class GeneratedSQL(BaseModel):
    sql: str = Field(max_length=12000)
    explanation: str = Field(max_length=2000)
    answerable: bool = True


class SQLResult(BaseModel):
    sql: str
    columns: list[str]
    rows: list[list[Any]]
    row_count: int
    truncated: bool
    latency_ms: float


class SQLIntelligenceResponse(BaseModel):
    question: str
    explanation: str
    result: SQLResult
    statistics: dict = Field(default_factory=dict)
    chart: dict | None = None
    provider: str | None = None
    model: str | None = None
    usage: dict = Field(default_factory=dict)
    latency_ms: float = 0
