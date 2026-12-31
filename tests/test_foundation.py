import sqlite3

import pytest
from pydantic import ValidationError

from backend.config import Settings, get_settings
from backend.database import connect, init_app_db
from scripts.seed_business import seed_business


def test_root(client):
    response = client.get("/api")
    assert response.status_code == 200
    assert response.json()["name"] == "Mindful"


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_settings(client):
    response = client.get("/api/settings")
    assert response.status_code == 200
    assert response.json()["limits"]["max_tool_calls"] <= 5


def test_api_keys_not_exposed(client):
    response = client.get("/api/settings")
    assert "test-gemini-secret" not in response.text
    assert "test-groq-secret" not in response.text


def test_overview(client):
    response = client.get("/api/overview")
    assert response.status_code == 200
    assert response.json()["documents"] == 0
    assert response.json()["business_records"] == 8896


def test_application_schema(tmp_path):
    path = tmp_path / "app.db"
    init_app_db(path)

    with connect(path) as connection:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()

    tables = {row["name"] for row in rows}

    assert {
        "documents",
        "chunks",
        "conversations",
        "messages",
        "executions",
        "tool_traces",
        "reports",
    }.issubset(tables)


def test_seed_counts(tmp_path):
    counts = seed_business(tmp_path / "business.db")
    assert counts["customers"] == 300
    assert counts["transactions"] == 5000
    assert sum(counts.values()) == 8896


def test_seed_idempotency(tmp_path):
    path = tmp_path / "business.db"
    first = seed_business(path)
    second = seed_business(path)
    assert first == second


def test_readonly_database(tmp_path):
    path = tmp_path / "business.db"
    seed_business(path)

    with (
        connect(path, readonly=True) as connection,
        pytest.raises(sqlite3.OperationalError),
    ):
        connection.execute("DELETE FROM customers")


def test_database_isolation(client):
    settings = get_settings()

    with (
        connect(
            settings.business_db,
            readonly=True,
        ) as connection,
        pytest.raises(sqlite3.OperationalError),
    ):
        connection.execute("SELECT * FROM conversations")


def test_foreign_key_enforcement(tmp_path):
    path = tmp_path / "app.db"
    init_app_db(path)

    with pytest.raises(sqlite3.IntegrityError), connect(path) as connection:
        connection.execute(
            """
                INSERT INTO chunks (
                    id,
                    document_id,
                    chunk_index,
                    content
                )
                VALUES ('c1', 'missing', 0, 'sample')
                """
        )


def test_transaction_rollback(tmp_path):
    path = tmp_path / "app.db"
    init_app_db(path)

    with pytest.raises(RuntimeError), connect(path) as connection:
        connection.execute(
            """
                INSERT INTO conversations (id, title)
                VALUES ('c1', 'Test')
                """
        )
        raise RuntimeError("rollback")

    with connect(path) as connection:
        count = connection.execute("SELECT COUNT(*) FROM conversations").fetchone()[0]

    assert count == 0


def test_tool_limit_validation():
    with pytest.raises(ValidationError):
        Settings(max_tool_calls=6)


def test_invalid_sql_row_limit():
    with pytest.raises(ValidationError):
        Settings(max_sql_rows=0)


def test_monetary_storage(tmp_path):
    path = tmp_path / "business.db"
    seed_business(path)

    with connect(path, readonly=True) as connection:
        result = connection.execute(
            """
            SELECT COUNT(*)
            FROM transactions
            WHERE typeof(amount_paise) != 'integer'
            """
        ).fetchone()[0]

    assert result == 0
