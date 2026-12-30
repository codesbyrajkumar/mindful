import re

from backend.intelligence.rag_schemas import (
    Citation,
    GeneratedAnswer,
)


class CitationValidationError(ValueError):
    pass


def normalize_text(text: str) -> str:
    return " ".join(text.split())


def validate_citations(
    generated: GeneratedAnswer,
    sources: dict,
) -> list[Citation]:
    if generated.insufficient_evidence:
        return []

    if not generated.citations:
        raise CitationValidationError("Generated answer has no citations")

    validated = []
    seen = set()

    for reference in generated.citations:
        source = sources.get(reference.source_id)

        if source is None:
            raise CitationValidationError("Unknown source identifier")

        quote = normalize_text(reference.quote)
        content = normalize_text(source["content"])

        if len(quote) < 10 or quote not in content:
            raise CitationValidationError("Citation quote not found in source")

        key = (reference.source_id, quote)

        if key in seen:
            continue

        seen.add(key)

        validated.append(
            Citation(
                source_id=reference.source_id,
                chunk_id=source["chunk_id"],
                document_id=source["document_id"],
                filename=source["filename"],
                page_number=source["page_number"],
                quote=reference.quote,
                score=source["score"],
            )
        )

    answer_ids = set(re.findall(r"\[(S\d+)\]", generated.answer))

    citation_ids = {citation.source_id for citation in validated}

    if not answer_ids:
        raise CitationValidationError("Answer has no inline source references")

    if answer_ids != citation_ids:
        raise CitationValidationError("Inline references and citations do not match")

    return validated
