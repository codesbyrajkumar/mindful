import json
from pathlib import Path
from uuid import uuid4

from backend.config import get_settings
from backend.database import get_app_connection
from backend.ingestion.chunker import chunk_sections
from backend.ingestion.parsers import parse_document
from backend.retrieval.embeddings import get_embedding_engine
from backend.retrieval.repository import init_embedding_table
from backend.schemas import DocumentResponse
from backend.security.uploads import validate_upload

MAX_CHUNKS_PER_DOCUMENT = 5000


class DuplicateDocumentError(ValueError):
    pass


def ingest_document(
    filename: str,
    content: bytes,
) -> DocumentResponse:
    settings = get_settings()
    settings.prepare_directories()
    init_embedding_table()

    extension, file_hash = validate_upload(
        filename,
        content,
    )

    with get_app_connection() as connection:
        existing = connection.execute(
            """
            SELECT id
            FROM documents
            WHERE file_hash = ?
            """,
            (file_hash,),
        ).fetchone()

    if existing:
        raise DuplicateDocumentError("Document already exists")

    document_id = str(uuid4())

    path = settings.upload_dir / (document_id + extension)

    path.write_bytes(content)

    committed = False

    try:
        sections = parse_document(path)

        engine = get_embedding_engine()

        chunks = chunk_sections(
            document_id,
            sections,
            engine.tokenizer,
        )

        if not chunks:
            raise ValueError("No valid chunks generated")

        if len(chunks) > MAX_CHUNKS_PER_DOCUMENT:
            raise ValueError("Document chunk limit exceeded")

        embeddings = engine.encode([chunk.content for chunk in chunks])

        page_count = max(
            (section.page_number or 0 for section in sections),
            default=0,
        )

        with get_app_connection() as connection:
            connection.execute(
                """
                INSERT INTO documents (
                    id,
                    filename,
                    stored_path,
                    file_type,
                    file_hash,
                    file_size,
                    page_count,
                    chunk_count,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    document_id,
                    filename,
                    str(path),
                    extension.removeprefix("."),
                    file_hash,
                    len(content),
                    page_count,
                    len(chunks),
                    "ready",
                ),
            )

            connection.executemany(
                """
                INSERT INTO chunks (
                    id,
                    document_id,
                    chunk_index,
                    page_number,
                    content,
                    metadata
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        chunk.id,
                        chunk.document_id,
                        chunk.chunk_index,
                        chunk.page_number,
                        chunk.content,
                        json.dumps(chunk.metadata),
                    )
                    for chunk in chunks
                ],
            )

            connection.executemany(
                """
                INSERT INTO chunk_embeddings (
                    chunk_id,
                    dimension,
                    embedding
                )
                VALUES (?, ?, ?)
                """,
                [
                    (
                        chunk.id,
                        engine.dimension,
                        vector.tobytes(),
                    )
                    for chunk, vector in zip(
                        chunks,
                        embeddings,
                        strict=True,
                    )
                ],
            )

        committed = True

    finally:
        if not committed:
            path.unlink(missing_ok=True)

    return get_document(document_id)


def get_document(
    document_id: str,
) -> DocumentResponse:
    with get_app_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

    if row is None:
        raise LookupError("Document not found")

    return DocumentResponse(**dict(row))


def list_documents() -> list[DocumentResponse]:
    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM documents
            ORDER BY created_at DESC, id
            """
        ).fetchall()

    return [DocumentResponse(**dict(row)) for row in rows]


def delete_document(document_id: str):
    with get_app_connection() as connection:
        row = connection.execute(
            """
            SELECT stored_path
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

        if row is None:
            raise LookupError("Document not found")

        path = Path(row["stored_path"]).resolve()

        upload_dir = get_settings().upload_dir.resolve()

        if not path.is_relative_to(upload_dir):
            raise ValueError("Invalid stored file path")

        connection.execute(
            """
            DELETE FROM documents
            WHERE id = ?
            """,
            (document_id,),
        )

    path.unlink(missing_ok=True)
