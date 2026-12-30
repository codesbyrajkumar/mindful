import json
from uuid import uuid4

from backend.database import get_app_connection
from backend.intelligence.rag_schemas import (
    ChatResponse,
    ConversationResponse,
    MessageResponse,
)


def create_conversation(title: str) -> str:
    conversation_id = str(uuid4())

    with get_app_connection() as connection:
        connection.execute(
            """
            INSERT INTO conversations (id, title)
            VALUES (?, ?)
            """,
            (conversation_id, title[:100]),
        )

    return conversation_id


def get_conversation(
    conversation_id: str,
) -> ConversationResponse:
    with get_app_connection() as connection:
        row = connection.execute(
            """
            SELECT id, title, created_at, updated_at
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,),
        ).fetchone()

    if row is None:
        raise LookupError("Conversation not found")

    return ConversationResponse(**dict(row))


def list_conversations() -> list[ConversationResponse]:
    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, created_at, updated_at
            FROM conversations
            ORDER BY updated_at DESC, id
            """
        ).fetchall()

    return [ConversationResponse(**dict(row)) for row in rows]


def get_messages(
    conversation_id: str,
) -> list[MessageResponse]:
    get_conversation(conversation_id)

    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, role, content, citations,
                   metadata, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY rowid
            """,
            (conversation_id,),
        ).fetchall()

    messages = []

    for row in rows:
        data = dict(row)
        data["citations"] = json.loads(data["citations"])
        data["metadata"] = json.loads(data["metadata"])

        messages.append(MessageResponse(**data))

    return messages


def get_recent_history(
    conversation_id: str,
    limit: int = 4,
) -> list[dict]:
    get_conversation(conversation_id)

    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT role, content
            FROM messages
            WHERE conversation_id = ?
            ORDER BY rowid DESC
            LIMIT ?
            """,
            (conversation_id, limit),
        ).fetchall()

    return [
        {
            "role": row["role"],
            "content": row["content"][:400],
        }
        for row in reversed(rows)
    ]


def save_exchange(
    conversation_id: str,
    question: str,
    response: ChatResponse,
):
    citations = [citation.model_dump() for citation in response.citations]

    metadata = {
        "provider": response.provider,
        "model": response.model,
        "mode": response.mode,
        "latency_ms": response.latency_ms,
        "usage": response.usage,
    }

    with get_app_connection() as connection:
        connection.executemany(
            """
            INSERT INTO messages (
                id, conversation_id, role,
                content, citations, metadata
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    str(uuid4()),
                    conversation_id,
                    "user",
                    question,
                    "[]",
                    "{}",
                ),
                (
                    str(uuid4()),
                    conversation_id,
                    "assistant",
                    response.answer,
                    json.dumps(citations),
                    json.dumps(metadata),
                ),
            ],
        )

        connection.execute(
            """
            UPDATE conversations
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (conversation_id,),
        )


def delete_conversation(conversation_id: str):
    with get_app_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM conversations
            WHERE id = ?
            """,
            (conversation_id,),
        )

        if cursor.rowcount == 0:
            raise LookupError("Conversation not found")
