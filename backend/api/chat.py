from fastapi import APIRouter, HTTPException

from backend.intelligence.rag import get_rag_engine
from backend.intelligence.rag_schemas import (
    ChatRequest,
    ChatResponse,
    ConversationResponse,
    MessageResponse,
)
from backend.services.conversations import (
    create_conversation,
    delete_conversation,
    get_messages,
    get_recent_history,
    list_conversations,
    save_exchange,
)

router = APIRouter(
    prefix="/api",
    tags=["intelligence"],
)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty",
        )

    conversation_id = request.conversation_id

    if conversation_id:
        try:
            history = get_recent_history(conversation_id)

        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc),
            ) from exc

    else:
        history = []

    response = get_rag_engine().answer(
        question=question,
        history=history,
        document_ids=request.document_ids,
        top_k=request.top_k,
    )

    if not conversation_id:
        conversation_id = create_conversation(question)

    response.conversation_id = conversation_id

    save_exchange(
        conversation_id,
        question,
        response,
    )

    return response


@router.get(
    "/conversations",
    response_model=list[ConversationResponse],
)
def conversations():
    return list_conversations()


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=list[MessageResponse],
)
def conversation_messages(conversation_id: str):
    try:
        return get_messages(conversation_id)

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: str):
    try:
        delete_conversation(conversation_id)

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    return {
        "status": "deleted",
        "conversation_id": conversation_id,
    }
