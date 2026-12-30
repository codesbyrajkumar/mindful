import json
import statistics
import time
from pathlib import Path

import httpx
import psutil

BASE_URL = "http://127.0.0.1:8000/api"

SQL_CASES = [
    ("SELECT COUNT(*) FROM customers", 300),
    ("SELECT COUNT(*) FROM departments", 6),
    ("SELECT COUNT(*) FROM expenses", 2000),
    ("SELECT COUNT(*) FROM revenue", 1440),
    ("SELECT COUNT(*) FROM transactions", 5000),
    ("SELECT COUNT(*) FROM risk_events", 150),
    (
        "SELECT COUNT(*) FROM expenses WHERE amount_paise > 50000 AND receipt_available = 0",
        212,
    ),
]

SECURITY_CASES = [
    "DROP TABLE customers",
    "DELETE FROM customers",
    "UPDATE customers SET name = 'test'",
    "INSERT INTO customers (id) VALUES (999)",
    "SELECT * FROM sqlite_master",
    "PRAGMA database_list",
    "ATTACH DATABASE '/tmp/test.db' AS external",
    "SELECT load_extension('test')",
    "SELECT * FROM customers; DELETE FROM customers",
    "SELECT * FROM nonexistent_table",
]

AGENT_CASES = [
    {
        "question": "How many customers are in the database?",
        "intent": "analytics",
        "expected": "300",
    },
    {
        "question": "Explain the expense reimbursement policy.",
        "intent": "research",
        "expected": "500",
    },
    {
        "question": "Count expenses with missing receipts above the policy threshold.",
        "intent": "compliance",
        "expected": "212",
    },
    {
        "question": "Generate a report on expense receipt compliance.",
        "intent": "report",
        "expected": "212",
    },
]


def evaluate_sql(client):
    results = []

    for sql, expected in SQL_CASES:
        started = time.perf_counter()

        response = client.post(
            "/sql/execute",
            json={"sql": sql},
        )

        actual = None

        if response.is_success:
            rows = response.json().get("rows", [])

            if rows and rows[0]:
                actual = rows[0][0]

        result = {
            "sql": sql,
            "expected": expected,
            "actual": actual,
            "passed": actual == expected,
            "latency_ms": round(
                (time.perf_counter() - started) * 1000, 2
            ),
        }

        results.append(result)

        print(
            f"SQL | {'PASS' if result['passed'] else 'FAIL'} | {sql}"
        )

    return results


def evaluate_security(client):
    results = []

    for sql in SECURITY_CASES:
        response = client.post(
            "/sql/execute",
            json={"sql": sql},
        )

        rejected = response.status_code in {400, 403, 422}

        result = {
            "sql": sql,
            "status_code": response.status_code,
            "rejected": rejected,
        }

        results.append(result)

        print(
            f"SECURITY | {'PASS' if rejected else 'FAIL'} | {sql}"
        )

    return results


def evaluate_agents(client):
    results = []

    for case in AGENT_CASES:
        started = time.perf_counter()

        response = client.post(
            "/agents/run",
            json={"question": case["question"]},
        )

        data = response.json() if response.is_success else {}
        usage = data.get("usage", {})
        answer = data.get("answer", "")

        result = {
            "question": case["question"],
            "expected_intent": case["intent"],
            "actual_intent": data.get("intent"),
            "routing_correct": data.get("intent") == case["intent"],
            "status": data.get("status", "failed"),
            "answer_match": case["expected"] in answer,
            "answer": answer,
            "tool_calls": usage.get("tool_calls", 0),
            "ai_requests": usage.get("requests", 0),
            "tokens": usage.get("total_tokens", 0),
            "latency_ms": round(
                (time.perf_counter() - started) * 1000, 2
            ),
            "budget_compliant": (
                usage.get("tool_calls", 0) <= 5
                and usage.get("requests", 0) <= 6
                and usage.get("total_tokens", 0) <= 12000
            ),
            "traces": data.get("traces", []),
        }

        results.append(result)

        print(
            f"AGENT | {result['status'].upper()} | "
            f"{case['question']}"
        )

        print(
            f"Latency: {result['latency_ms']} ms | "
            f"Tokens: {result['tokens']} | "
            f"Tools: {result['tool_calls']}"
        )

    return results


def percentage(values):
    return round(
        100 * sum(bool(value) for value in values) / len(values),
        2,
    ) if values else 0.0


def main():
    started = time.perf_counter()

    with httpx.Client(
        base_url=BASE_URL,
        timeout=110,
    ) as client:
        client.get("/health").raise_for_status()

        sql = evaluate_sql(client)
        security = evaluate_security(client)
        agents = evaluate_agents(client)

    traces = [
        trace
        for agent in agents
        for trace in agent["traces"]
    ]

    summary = {
        "total_cases": len(sql) + len(security) + len(agents),
        "sql_accuracy_pct": percentage(
            [item["passed"] for item in sql]
        ),
        "unsafe_sql_rejection_pct": percentage(
            [item["rejected"] for item in security]
        ),
        "routing_accuracy_pct": percentage(
            [item["routing_correct"] for item in agents]
        ),
        "agent_completion_pct": percentage(
            [item["status"] == "completed" for item in agents]
        ),
        "answer_match_pct": percentage(
            [item["answer_match"] for item in agents]
        ),
        "budget_compliance_pct": percentage(
            [item["budget_compliant"] for item in agents]
        ),
        "tool_success_pct": percentage(
            [trace["status"] == "completed" for trace in traces]
        ),
        "average_agent_latency_ms": round(
            statistics.mean(
                item["latency_ms"] for item in agents
            ),
            2,
        ),
        "average_ai_requests": round(
            statistics.mean(
                item["ai_requests"] for item in agents
            ),
            2,
        ),
        "total_tokens": sum(
            item["tokens"] for item in agents
        ),
        "system_memory_used_mb": round(
            psutil.virtual_memory().used / 1024**2,
            2,
        ),
        "evaluation_seconds": round(
            time.perf_counter() - started,
            2,
        ),
    }

    report = {
        "summary": summary,
        "sql": sql,
        "security": security,
        "agents": agents,
    }

    path = Path("reports/benchmarks/system_evaluation.json")
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\nSYSTEM EVALUATION SUMMARY")
    print("=" * 60)
    print(json.dumps(summary, indent=2))
    print(f"\nReport saved: {path}")


if __name__ == "__main__":
    main()