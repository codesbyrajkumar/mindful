from typing import Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = None
    document_ids: list[str] | None = None
    top_k: int = Field(default=5, ge=1, le=10)


class EvidenceReference(BaseModel):
    source_id: str
    quote: str = Field(min_length=10, max_length=1500)


class GeneratedAnswer(BaseModel):
    answer: str = Field(min_length=1, max_length=10000)
    insufficient_evidence: bool = False
    citations: list[EvidenceReference] = Field(
        default_factory=list,
        max_length=10,
    )


class Citation(BaseModel):
    source_id: str
    chunk_id: str
    document_id: str
    filename: str
    page_number: int | None = None
    quote: str
    score: float


class ChatResponse(BaseModel):
    conversation_id: str | None = None
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    mode: Literal[
        "generated",
        "retrieval_only",
        "insufficient_evidence",
    ]
    provider: str | None = None
    model: str | None = None
    latency_ms: float = 0
    usage: dict = Field(default_factory=dict)


class ConversationResponse(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    citations: list[dict] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)
    created_at: str
