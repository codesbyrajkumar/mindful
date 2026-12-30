import os
from pathlib import Path
from uuid import uuid4

import faiss
import numpy as np


class VectorStore:
    def __init__(
        self,
        path: Path,
        dimension: int = 384,
    ):
        self.path = path
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)

    @property
    def size(self) -> int:
        return self.index.ntotal

    def build(self, vectors: np.ndarray):
        vectors = np.ascontiguousarray(
            vectors,
            dtype=np.float32,
        )

        if vectors.ndim != 2:
            raise ValueError("Vectors must be two-dimensional")

        if vectors.shape[1] != self.dimension:
            raise ValueError("Invalid vector dimension")

        if not np.isfinite(vectors).all():
            raise ValueError("Invalid vector values")

        self.index = faiss.IndexFlatIP(self.dimension)

        if len(vectors):
            vectors = vectors.copy()
            faiss.normalize_L2(vectors)
            self.index.add(vectors)

    def search(
        self,
        vector: np.ndarray,
        top_k: int = 10,
    ) -> list[tuple[int, float]]:
        if not self.size or top_k <= 0:
            return []

        query = np.ascontiguousarray(
            vector.reshape(1, -1),
            dtype=np.float32,
        ).copy()

        if query.shape[1] != self.dimension:
            raise ValueError("Invalid query dimension")

        faiss.normalize_L2(query)

        scores, indices = self.index.search(
            query,
            min(top_k, self.size),
        )

        return [
            (int(index), float(score))
            for index, score in zip(
                indices[0],
                scores[0],
                strict=True,
            )
            if index >= 0
        ]

    def save(self):
        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary = self.path.with_name(f"{self.path.name}.{uuid4().hex}.tmp")

        try:
            faiss.write_index(
                self.index,
                str(temporary),
            )

            os.replace(temporary, self.path)

        finally:
            temporary.unlink(missing_ok=True)

    def load(self):
        index = faiss.read_index(str(self.path))

        if index.d != self.dimension:
            raise ValueError("Index dimension mismatch")

        self.index = index
