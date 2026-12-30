from functools import lru_cache
from time import perf_counter

from pydantic import ValidationError

from backend.intelligence.budget import (
    BudgetExceededError,
    WorkflowBudget,
)
from backend.intelligence.citations import (
    CitationValidationError,
    validate_citations,
)
from backend.intelligence.gateway import (
    ProvidersUnavailableError,
    get_gateway,
)
from backend.intelligence.prompts import (
    SYSTEM_PROMPT,
    build_evidence,
    build_user_prompt,
)
from backend.intelligence.rag_schemas import (
    ChatResponse,
    Citation,
    GeneratedAnswer,
)
from backend.intelligence.schemas import AIRequest
from backend.retrieval.hybrid import get_retriever


class RAGEngine:
    def __init__(self, retriever=None, gateway=None):
        self.retriever = retriever if retriever is not None else get_retriever()

        self.gateway = gateway if gateway is not None else get_gateway()

    def insufficient_response(
        self,
        started: float,
        budget: WorkflowBudget,
    ) -> ChatResponse:
        return ChatResponse(
            answer=(
                "The available documents do not provide "
                "sufficient evidence to answer this question."
            ),
            mode="insufficient_evidence",
            latency_ms=(perf_counter() - started) * 1000,
            usage=budget.snapshot(),
        )

    def retrieval_only(
        self,
        sources: dict,
        started: float,
        budget: WorkflowBudget,
    ) -> ChatResponse:
        citations = []
        excerpts = []

        for source_id, source in sources.items():
            quote = source["content"][:600]

            citations.append(
                Citation(
                    source_id=source_id,
                    chunk_id=source["chunk_id"],
                    document_id=source["document_id"],
                    filename=source["filename"],
                    page_number=source["page_number"],
                    quote=quote,
                    score=source["score"],
                )
            )

            excerpts.append(f"[{source_id}] {source['filename']}\n{quote}")

        answer = (
            "A validated AI-generated answer is unavailable. "
            "The following retrieved excerpts may be relevant "
            "but have not been verified to answer your question."
            "\n\n" + "\n\n".join(excerpts)
        )

        return ChatResponse(
            answer=answer,
            citations=citations,
            mode="retrieval_only",
            latency_ms=(perf_counter() - started) * 1000,
            usage=budget.snapshot(),
        )

    def answer(
        self,
        question: str,
        history: list[dict] | None = None,
        document_ids: list[str] | None = None,
        top_k: int = 5,
        budget: WorkflowBudget | None = None,
    ) -> ChatResponse:
        started = perf_counter()

        budget = budget or WorkflowBudget.from_settings()

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty")

        retrieval_query = question

        previous_questions = [
            message["content"]
            for message in (history or [])
            if message["role"] == "user"
        ]

        if previous_questions and len(question.split()) <= 12:
            retrieval_query = previous_questions[-1] + "\n" + question

        results = self.retriever.search(
            query=retrieval_query,
            top_k=top_k,
            document_ids=document_ids,
        )

        if not results:
            return self.insufficient_response(
                started,
                budget,
            )

        sources = build_evidence(results)

        if not sources:
            return self.insufficient_response(
                started,
                budget,
            )

        request = AIRequest(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=build_user_prompt(
                question,
                sources,
                history,
            ),
            temperature=0.1,
            max_output_tokens=1024,
            json_mode=True,
        )

        try:
            result = self.gateway.generate(
                request,
                budget,
            )

            generated = GeneratedAnswer.model_validate_json(result.response.text)

            if generated.insufficient_evidence:
                return self.insufficient_response(
                    started,
                    budget,
                )

            citations = validate_citations(
                generated,
                sources,
            )

        except (
            ProvidersUnavailableError,
            BudgetExceededError,
            ValidationError,
            CitationValidationError,
        ):
            return self.retrieval_only(
                sources,
                started,
                budget,
            )

        return ChatResponse(
            answer=generated.answer,
            citations=citations,
            mode="generated",
            provider=result.response.provider,
            model=result.response.model,
            latency_ms=(perf_counter() - started) * 1000,
            usage=budget.snapshot(),
        )


@lru_cache
def get_rag_engine() -> RAGEngine:
    return RAGEngine()
