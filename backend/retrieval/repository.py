import json

import numpy as np

from backend.database import get_app_connection


def init_embedding_table():
    with get_app_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS chunk_embeddings (
                chunk_id TEXT PRIMARY KEY,
                dimension INTEGER NOT NULL,
                embedding BLOB NOT NULL,
                FOREIGN KEY (chunk_id)
                    REFERENCES chunks(id)
                    ON DELETE CASCADE
            )
            """
        )


def load_corpus():
    init_embedding_table()

    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                c.id AS chunk_id,
                c.document_id,
                c.content,
                c.page_number,
                c.metadata,
                d.filename,
                e.embedding,
                e.dimension
            FROM chunks c
            JOIN documents d
                ON c.document_id = d.id
            JOIN chunk_embeddings e
                ON c.id = e.chunk_id
            WHERE d.status = 'ready'
            ORDER BY c.document_id, c.chunk_index
            """
        ).fetchall()

    records = []
    vectors = []

    for row in rows:
        vector = np.frombuffer(
            row["embedding"],
            dtype=np.float32,
        )

        if row["dimension"] != 384 or vector.size != 384:
            raise ValueError("Invalid stored embedding")

        records.append(
            {
                "chunk_id": row["chunk_id"],
                "document_id": row["document_id"],
                "filename": row["filename"],
                "content": row["content"],
                "page_number": row["page_number"],
                "metadata": json.loads(row["metadata"]),
            }
        )

        vectors.append(vector)

    matrix = (
        np.stack(vectors).astype(np.float32)
        if vectors
        else np.empty((0, 384), dtype=np.float32)
    )

    return records, matrix
