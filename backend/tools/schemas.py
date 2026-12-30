from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ToolInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SearchDocumentsInput(ToolInput):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=10)
    document_ids: list[str] | None = Field(
        default=None,
        max_length=100,
    )


class RetrieveDocumentInput(ToolInput):
    document_id: str = Field(min_length=1, max_length=100)
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=10, ge=1, le=20)


class InspectSchemaInput(ToolInput):
    pass


class ExecuteSQLInput(ToolInput):
    sql: str = Field(min_length=1, max_length=12000)


class StatisticsInput(ToolInput):
    columns: list[str] = Field(min_length=1, max_length=50)
    rows: list[list[Any]] = Field(max_length=500)


class ChartInput(StatisticsInput):
    pass


class GenerateReportInput(ToolInput):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=30000)
    citations: list[dict] = Field(
        default_factory=list,
        max_length=30,
    )
