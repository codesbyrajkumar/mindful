from statistics import mean
from time import perf_counter

from backend.retrieval.hybrid import get_retriever

CASES = [
    (
        "What expenses require receipts?",
        "expense_policy.txt",
    ),
    (
        "What is the expense submission deadline?",
        "expense_policy.txt",
    ),
    (
        "How quickly should critical risks be escalated?",
        "risk_policy.txt",
    ),
    (
        "What is enhanced due diligence?",
        "risk_policy.txt",
    ),
    (
        "What was annual operating profit?",
        "financial_report.txt",
    ),
    (
        "Which departments contributed most revenue?",
        "financial_report.txt",
    ),
    (
        "What is the minimum password length?",
        "information_security.txt",
    ),
    (
        "When should security incidents be reported?",
        "information_security.txt",
    ),
    (
        "How many vendors must be evaluated?",
        "procurement_policy.txt",
    ),
    (
        "How long are procurement records retained?",
        "procurement_policy.txt",
    ),
    (
        "What is the customer complaint response deadline?",
        "customer_policy.txt",
    ),
    (
        "Who approves high-risk customer onboarding?",
        "customer_policy.txt",
    ),
]


def main():
    retriever = get_retriever()

    hits_at_1 = []
    hits_at_3 = []
    hits_at_5 = []
    reciprocal_ranks = []
    latencies = []

    retriever.refresh()

    for query, expected in CASES:
        start = perf_counter()

        results = retriever.search(
            query,
            top_k=5,
        )

        latency = (perf_counter() - start) * 1000

        latencies.append(latency)

        filenames = [result.filename for result in results]

        hits_at_1.append(expected in filenames[:1])

        hits_at_3.append(expected in filenames[:3])

        hits_at_5.append(expected in filenames[:5])

        rank = next(
            (
                index
                for index, filename in enumerate(
                    filenames,
                    1,
                )
                if filename == expected
            ),
            None,
        )

        reciprocal_ranks.append(1 / rank if rank else 0)

        status = "PASS" if rank else "FAIL"

        print(f"{status} | rank={rank} | {latency:.2f} ms | {query}")

    print("\n========== RETRIEVAL EVALUATION ==========")
    print("Queries:", len(CASES))
    print(f"Recall@1: {mean(hits_at_1):.2%}")
    print(f"Recall@3: {mean(hits_at_3):.2%}")
    print(f"Recall@5: {mean(hits_at_5):.2%}")
    print(f"MRR@5: {mean(reciprocal_ranks):.4f}")
    print(f"Mean latency: {mean(latencies):.2f} ms")
    print(f"Maximum latency: {max(latencies):.2f} ms")
    print("Indexed chunks:", len(retriever.records))


if __name__ == "__main__":
    main()
