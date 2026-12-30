from backend.agents.context import ExecutionContext
from backend.agents.schemas import ToolName
from backend.intelligence.citations import validate_citations
from backend.intelligence.rag_schemas import GeneratedAnswer


def get_sources(context: ExecutionContext) -> dict:
    return context.shared_data.setdefault("sources", {})


def add_source(
    context: ExecutionContext,
    chunk: dict,
):
    sources = get_sources(context)

    chunk_id = chunk["chunk_id"]

    for source in sources.values():
        if source["chunk_id"] == chunk_id:
            return source

    source_id = f"S{len(sources) + 1}"

    source = {
        "source_id": source_id,
        "chunk_id": chunk_id,
        "document_id": chunk["document_id"],
        "filename": chunk["filename"],
        "page_number": chunk.get("page_number"),
        "content": chunk["content"],
        "score": chunk.get("score", 0.0),
    }

    sources[source_id] = source

    return source


def collect_evidence(
    context: ExecutionContext,
    tool: ToolName,
    result: dict,
) -> dict:
    if tool == ToolName.SEARCH_DOCUMENTS:
        sources = [add_source(context, chunk) for chunk in result["results"]]

        return {
            "count": len(sources),
            "sources": sources,
        }

    if tool == ToolName.RETRIEVE_DOCUMENT:
        document = result["document"]

        sources = [
            add_source(
                context,
                {
                    "chunk_id": chunk["id"],
                    "document_id": document["id"],
                    "filename": document["filename"],
                    "page_number": chunk["page_number"],
                    "content": chunk["content"],
                },
            )
            for chunk in result["chunks"]
        ]

        return {
            "document": document,
            "sources": sources,
            "has_more": result["has_more"],
        }

    return result


def validate_agent_evidence(
    answer: str,
    citations: list,
    context: ExecutionContext,
) -> list[dict]:
    generated = GeneratedAnswer(
        answer=answer,
        citations=citations,
    )

    validated = validate_citations(
        generated,
        get_sources(context),
    )

    return [citation.model_dump() for citation in validated]
