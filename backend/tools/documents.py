import json

from backend.database import get_app_connection
from backend.ingestion.pipeline import get_document
from backend.retrieval.hybrid import get_retriever
from backend.tools.schemas import (
    RetrieveDocumentInput,
    SearchDocumentsInput,
)


def search_documents(
    arguments: SearchDocumentsInput,
) -> dict:
    results = get_retriever().search(
        query=arguments.query,
        top_k=arguments.top_k,
        document_ids=arguments.document_ids,
    )

    return {
        "query": arguments.query,
        "count": len(results),
        "results": [result.model_dump() for result in results],
    }


def retrieve_document(
    arguments: RetrieveDocumentInput,
) -> dict:
    document = get_document(arguments.document_id)

    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, chunk_index, page_number,
                   content, metadata
            FROM chunks
            WHERE document_id = ?
            ORDER BY chunk_index
            LIMIT ? OFFSET ?
            """,
            (
                arguments.document_id,
                arguments.limit,
                arguments.offset,
            ),
        ).fetchall()

    chunks = []

    for row in rows:
        chunk = dict(row)
        chunk["metadata"] = json.loads(chunk["metadata"])
        chunks.append(chunk)

    return {
        "document": document.model_dump(),
        "chunks": chunks,
        "offset": arguments.offset,
        "returned_chunks": len(chunks),
        "total_chunks": document.chunk_count,
        "has_more": (arguments.offset + len(chunks) < document.chunk_count),
    }
