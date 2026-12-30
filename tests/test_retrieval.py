import numpy as np
import pytest

from backend.retrieval.hybrid import reciprocal_rank_fusion
from backend.retrieval.keyword_store import (
    KeywordStore,
    tokenize,
)
from backend.retrieval.vector_store import VectorStore


def test_tokenization():
    assert tokenize("Financial RISK!") == [
        "financial",
        "risk",
    ]


def test_empty_keyword_store():
    store = KeywordStore()

    assert store.search("finance") == []


def test_keyword_search():
    store = KeywordStore()

    store.build(
        [
            "finance revenue profit",
            "security password encryption",
            "customer complaints",
        ]
    )

    results = store.search("revenue")

    assert results[0][0] == 0


def test_keyword_no_match():
    store = KeywordStore()
    store.build(["finance", "security"])

    assert store.search("weather") == []


def test_empty_vector_store(tmp_path):
    store = VectorStore(
        tmp_path / "test.faiss",
        dimension=3,
    )

    assert store.search(np.array([1, 0, 0])) == []


def test_vector_search(tmp_path):
    store = VectorStore(
        tmp_path / "test.faiss",
        dimension=3,
    )

    store.build(np.eye(3, dtype=np.float32))

    results = store.search(
        np.array([1, 0, 0]),
        top_k=1,
    )

    assert results[0][0] == 0
    assert results[0][1] == pytest.approx(1.0)


def test_vector_persistence(tmp_path):
    path = tmp_path / "test.faiss"

    first = VectorStore(path, dimension=3)
    first.build(np.eye(3, dtype=np.float32))
    first.save()

    second = VectorStore(path, dimension=3)
    second.load()

    assert second.size == 3

    results = second.search(
        np.array([0, 1, 0]),
        top_k=1,
    )

    assert results[0][0] == 1


def test_invalid_dimension(tmp_path):
    store = VectorStore(
        tmp_path / "test.faiss",
        dimension=3,
    )

    with pytest.raises(ValueError):
        store.build(np.ones((2, 4)))


def test_rrf_combined_ranking():
    scores = reciprocal_rank_fusion(
        [
            [0, 1, 2],
            [1, 3, 0],
        ]
    )

    assert scores[1] > scores[2]
    assert scores[0] > scores[3]


def test_rrf_empty():
    assert reciprocal_rank_fusion([]) == {}


def test_rrf_formula():
    scores = reciprocal_rank_fusion([[0], [0]])

    assert scores[0] == pytest.approx(2 / 61)
