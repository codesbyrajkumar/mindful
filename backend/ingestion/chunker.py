from uuid import uuid4

from tokenizers import Tokenizer

from backend.schemas import DocumentChunk, ParsedSection


def chunk_sections(
    document_id: str,
    sections: list[ParsedSection],
    tokenizer: Tokenizer,
    chunk_size: int = 220,
    overlap: int = 40,
) -> list[DocumentChunk]:
    if chunk_size <= 0 or not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk configuration")

    chunks = []

    for section in sections:
        encoded = tokenizer.encode(
            section.content,
            add_special_tokens=False,
        )

        offsets = [(start, end) for start, end in encoded.offsets if end > start]

        if not offsets:
            continue

        start = 0

        while start < len(offsets):
            end = min(start + chunk_size, len(offsets))

            char_start = offsets[start][0]
            char_end = offsets[end - 1][1]

            content = section.content[char_start:char_end].strip()

            if content:
                chunks.append(
                    DocumentChunk(
                        id=str(uuid4()),
                        document_id=document_id,
                        chunk_index=len(chunks),
                        content=content,
                        page_number=section.page_number,
                        metadata={
                            **section.metadata,
                            "token_count": end - start,
                            "char_start": char_start,
                            "char_end": char_end,
                        },
                    )
                )

            if end == len(offsets):
                break

            start = end - overlap

    return chunks
