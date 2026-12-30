import random
from datetime import date, timedelta
from pathlib import Path

from backend.config import get_settings
from backend.database import connect

SCHEMA = """
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    annual_budget_paise INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    region TEXT NOT NULL,
    segment TEXT NOT NULL,
    risk_level TEXT NOT NULL,
    joined_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS revenue (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    department_id INTEGER NOT NULL,
    product TEXT NOT NULL,
    amount_paise INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    department_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    amount_paise INTEGER NOT NULL,
    approved INTEGER NOT NULL CHECK(approved IN (0, 1)),
    receipt_available INTEGER NOT NULL
        CHECK(receipt_available IN (0, 1)),
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    customer_id INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    amount_paise INTEGER NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE IF NOT EXISTS risk_events (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    customer_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    severity TEXT NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE INDEX IF NOT EXISTS idx_revenue_date
ON revenue(date);

CREATE INDEX IF NOT EXISTS idx_expenses_date
ON expenses(date);

CREATE INDEX IF NOT EXISTS idx_transactions_date
ON transactions(date);
"""


def seed_business(path: Path | None = None) -> dict[str, int]:
    path = path or get_settings().business_db
    rng = random.Random(42)

    start = date(2024, 1, 1)
    end = date(2025, 12, 31)

    def random_date() -> str:
        return (start + timedelta(days=rng.randint(0, (end - start).days))).isoformat()

    departments = [
        "Finance",
        "Operations",
        "Technology",
        "Risk",
        "Sales",
        "Compliance",
    ]

    products = [
        "Brokerage",
        "Advisory",
        "Subscription",
        "Processing",
    ]

    with connect(path) as connection:
        connection.executescript(SCHEMA)

        existing = connection.execute("SELECT COUNT(*) FROM departments").fetchone()[0]

        if existing == 0:
            connection.executemany(
                "INSERT INTO departments VALUES (?, ?, ?)",
                [
                    (
                        i,
                        name,
                        rng.randint(1000000, 10000000) * 100,
                    )
                    for i, name in enumerate(departments, 1)
                ],
            )

            connection.executemany(
                "INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?)",
                [
                    (
                        i,
                        f"Customer {i:04d}",
                        rng.choice(["North", "South", "East", "West"]),
                        rng.choice(["Retail", "SME", "Enterprise"]),
                        rng.choices(
                            ["Low", "Medium", "High"],
                            weights=[65, 25, 10],
                        )[0],
                        random_date(),
                    )
                    for i in range(1, 301)
                ],
            )

            connection.executemany(
                "INSERT INTO revenue VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        i,
                        random_date(),
                        rng.randint(1, 6),
                        rng.choice(products),
                        rng.randint(5000, 250000) * 100,
                    )
                    for i in range(1, 1441)
                ],
            )

            connection.executemany(
                "INSERT INTO expenses VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        i,
                        random_date(),
                        rng.randint(1, 6),
                        rng.choice(
                            [
                                "Travel",
                                "Software",
                                "Meals",
                                "Equipment",
                                "Marketing",
                            ]
                        ),
                        rng.randint(500, 150000) * 100,
                        int(rng.random() > 0.12),
                        int(rng.random() > 0.10),
                    )
                    for i in range(1, 2001)
                ],
            )

            connection.executemany(
                "INSERT INTO transactions VALUES (?, ?, ?, ?, ?, ?)",
                [
                    (
                        i,
                        random_date(),
                        rng.randint(1, 300),
                        rng.choice(
                            [
                                "Deposit",
                                "Withdrawal",
                                "Trade",
                                "Transfer",
                            ]
                        ),
                        rng.randint(100, 1000000) * 100,
                        rng.choices(
                            ["Completed", "Pending", "Failed"],
                            weights=[90, 7, 3],
                        )[0],
                    )
                    for i in range(1, 5001)
                ],
            )

            connection.executemany(
                "INSERT INTO risk_events VALUES (?, ?, ?, ?, ?, ?)",
                [
                    (
                        i,
                        random_date(),
                        rng.randint(1, 300),
                        rng.choice(
                            [
                                "Unusual Transaction",
                                "Missing KYC",
                                "Policy Exception",
                                "Documentation Gap",
                            ]
                        ),
                        rng.choice(["Low", "Medium", "High", "Critical"]),
                        rng.choice(["Open", "Resolved", "Review"]),
                    )
                    for i in range(1, 151)
                ],
            )

        tables = (
            "departments",
            "customers",
            "revenue",
            "expenses",
            "transactions",
            "risk_events",
        )

        return {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in tables
        }


if __name__ == "__main__":
    counts = seed_business()

    for table, count in counts.items():
        print(f"{table}: {count:,}")

    print(f"Total records: {sum(counts.values()):,}")
