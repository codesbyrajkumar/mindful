import pytest

from backend.intelligence.rag_schemas import ChatResponse
from backend.services.conversations import (
    create_conversation,
    delete_conversation,
    get_conversation,
    get_messages,
    get_recent_history,
    list_conversations,
    save_exchange,
)


def test_create_conversation(client):
    conversation_id = create_conversation("Expense policy")
    conversation = get_conversation(conversation_id)

    assert conversation.title == "Expense policy"


def test_list_conversations(client):
    create_conversation("First")
    create_conversation("Second")

    assert len(list_conversations()) == 2


def test_missing_conversation(client):
    with pytest.raises(LookupError):
        get_conversation("missing")


def test_save_exchange(client):
    conversation_id = create_conversation("Test")

    response = ChatResponse(
        answer="Receipts are required.",
        mode="generated",
        provider="gemini",
    )

    save_exchange(
        conversation_id,
        "What is the policy?",
        response,
    )

    messages = get_messages(conversation_id)

    assert len(messages) == 2
    assert messages[0].role == "user"
    assert messages[1].role == "assistant"
    assert messages[1].metadata["provider"] == "gemini"


def test_recent_history(client):
    conversation_id = create_conversation("Test")

    for index in range(3):
        save_exchange(
            conversation_id,
            f"Question {index}",
            ChatResponse(
                answer=f"Answer {index}",
                mode="retrieval_only",
            ),
        )

    history = get_recent_history(
        conversation_id,
        limit=2,
    )

    assert len(history) == 2
    assert history[0]["content"] == "Question 2"
    assert history[1]["content"] == "Answer 2"


def test_delete_conversation(client):
    conversation_id = create_conversation("Test")
    delete_conversation(conversation_id)

    with pytest.raises(LookupError):
        get_conversation(conversation_id)


def test_delete_missing_conversation(client):
    with pytest.raises(LookupError):
        delete_conversation("missing")


def test_conversation_api(client):
    create_conversation("Test")

    response = client.get("/api/conversations")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_missing_messages_api(client):
    response = client.get("/api/conversations/missing/messages")

    assert response.status_code == 404


def test_delete_conversation_api(client):
    conversation_id = create_conversation("Test")

    response = client.delete(f"/api/conversations/{conversation_id}")

    assert response.status_code == 200
    assert response.json()["status"] == "deleted"


def test_empty_chat_request(client):
    response = client.post(
        "/api/chat",
        json={"question": "   "},
    )

    assert response.status_code == 400


def test_missing_chat_conversation(client):
    response = client.post(
        "/api/chat",
        json={
            "question": "What is the policy?",
            "conversation_id": "missing",
        },
    )

    assert response.status_code == 404
