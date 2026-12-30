import hashlib
from functools import lru_cache
from threading import RLock

from backend.config import get_settings
from backend.retrieval.embeddings import get_embedding_engine
from backend.retrieval.keyword_store import KeywordStore
from backend.retrieval.repository import load_corpus
from backend.retrieval.vector_store import VectorStore
from backend.schemas import SearchResult


def reciprocal_rank_fusion(
    rankings: list[list[int]],
    constant: int = 60,
) -> dict[int, float]:
    scores = {}

    for ranking in rankings:
        for rank, index in enumerate(ranking, 1):
            scores[index] = scores.get(
                index,
                0.0,
            ) + 1.0 / (constant + rank)

    return scores


class HybridRetriever:
    def __init__(self):
        settings = get_settings()
        settings.prepare_directories()

        self.vector_store = VectorStore(settings.index_dir / "knowledge.faiss")

        self.keyword_store = KeywordStore()
        self.records = []
        self.fingerprint = None
        self.lock = RLock()

    def refresh(self):
        with self.lock:
            records, vectors = load_corpus()

            digest = hashlib.sha256()

            for record in records:
                digest.update(record["chunk_id"].encode())

            digest.update(vectors.tobytes())

            fingerprint = digest.hexdigest()

            if fingerprint == self.fingerprint:
                return

            self.vector_store.build(vectors)

            self.keyword_store.build([record["content"] for record in records])

            self.vector_store.save()

            self.records = records
            self.fingerprint = fingerprint

    def search(
        self,
        query: str,
        top_k: int = 5,
        document_ids: list[str] | None = None,
    ) -> list[SearchResult]:
        if not query.strip():
            return []

        with self.lock:
            self.refresh()

            if not self.records:
                return []

            engine = get_embedding_engine()
            vector = engine.encode([query])[0]

            allowed = set(document_ids) if document_ids is not None else None

            candidate_count = (
                len(self.records)
                if allowed is not None
                else min(
                    len(self.records),
                    max(top_k * 4, 20),
                )
            )

            semantic = self.vector_store.search(
                vector,
                candidate_count,
            )

            keyword = self.keyword_store.search(
                query,
                candidate_count,
            )

            def permitted(index):
                return allowed is None or self.records[index]["document_id"] in allowed

            semantic_ids = [index for index, _ in semantic if permitted(index)][
                : max(top_k * 4, 20)
            ]

            keyword_ids = [index for index, _ in keyword if permitted(index)][
                : max(top_k * 4, 20)
            ]

            scores = reciprocal_rank_fusion([semantic_ids, keyword_ids])

            semantic_ranks = {
                index: rank
                for rank, index in enumerate(
                    semantic_ids,
                    1,
                )
            }

            keyword_ranks = {
                index: rank
                for rank, index in enumerate(
                    keyword_ids,
                    1,
                )
            }

            ranked = sorted(
                scores,
                key=lambda index: (
                    -scores[index],
                    index,
                ),
            )[:top_k]

            return [
                SearchResult(
                    **self.records[index],
                    score=scores[index],
                    semantic_rank=semantic_ranks.get(index),
                    keyword_rank=keyword_ranks.get(index),
                )
                for index in ranked
            ]


@lru_cache
def get_retriever() -> HybridRetriever:
    return HybridRetriever()
