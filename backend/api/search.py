from fastapi import APIRouter

from backend.retrieval.hybrid import get_retriever
from backend.schemas import SearchRequest, SearchResult

router = APIRouter(
    prefix="/api/search",
    tags=["Search"],
)


@router.post(
    "",
    response_model=list[SearchResult],
)
def search_documents(request: SearchRequest):
    return get_retriever().search(
        query=request.query,
        top_k=request.top_k,
        document_ids=request.document_ids,
    )
