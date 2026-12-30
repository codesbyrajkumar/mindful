import re

import numpy as np
from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    return re.findall(
        r"\b\w+\b",
        text.lower(),
    )


class KeywordStore:
    def __init__(self):
        self.corpus = []
        self.index = None

    def build(self, documents: list[str]):
        self.corpus = [tokenize(document) for document in documents]

        self.index = (
            BM25Okapi(self.corpus) if self.corpus and any(self.corpus) else None
        )

    def search(
        self,
        query: str,
        top_k: int = 10,
    ) -> list[tuple[int, float]]:
        if self.index is None or top_k <= 0:
            return []

        tokens = tokenize(query)

        if not tokens:
            return []

        scores = self.index.get_scores(tokens)

        ranked = np.argsort(
            -scores,
            kind="stable",
        )

        query_tokens = set(tokens)

        results = []

        for index in ranked:
            if query_tokens.intersection(self.corpus[index]):
                results.append((int(index), float(scores[index])))

            if len(results) >= top_k:
                break

        return results
