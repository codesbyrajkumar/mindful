from time import perf_counter

import numpy as np
import psutil

from backend.retrieval.embeddings import get_embedding_engine


def main():
    process = psutil.Process()

    start = perf_counter()

    engine = get_embedding_engine()

    load_time = perf_counter() - start

    texts = [
        "The company reported higher quarterly revenue.",
        "Quarterly financial income increased.",
        "The weather is sunny today.",
        "Employees must submit receipts for expenses.",
        "Expense reimbursement requires supporting receipts.",
    ]

    start = perf_counter()

    embeddings = engine.encode(texts)

    inference_time = perf_counter() - start

    similarity = embeddings @ embeddings.T

    print("========== MINDFUL EMBEDDINGS ==========")
    print("Model: all-MiniLM-L6-v2")
    print("Runtime: ONNX CPU")
    print("Shape:", embeddings.shape)
    print("Data type:", embeddings.dtype)
    print("Model load seconds:", round(load_time, 4))
    print("Inference seconds:", round(inference_time, 4))
    print(
        "Memory MB:",
        round(process.memory_info().rss / 1024**2, 2),
    )

    print("Vector norms:")
    print(np.linalg.norm(embeddings, axis=1))

    print("Cosine similarity matrix:")
    print(np.round(similarity, 4))

    assert embeddings.shape == (5, 384)
    assert np.isfinite(embeddings).all()

    assert np.allclose(
        np.linalg.norm(embeddings, axis=1),
        1.0,
        atol=1e-5,
    )

    assert similarity[0, 1] > similarity[0, 2]
    assert similarity[3, 4] > similarity[3, 2]

    print("Embedding verification: PASS")


if __name__ == "__main__":
    main()
