import pytest

from backend.security.sql import (
    UnsafeSQLError,
    validate_sql,
)
from backend.sql.executor import execute_readonly_sql


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM customers",
        "DROP TABLE revenue",
        "UPDATE expenses SET approved = 1",
        "INSERT INTO customers VALUES (1)",
        "ALTER TABLE revenue ADD COLUMN test TEXT",
        "CREATE TABLE test (id INTEGER)",
        "PRAGMA database_list",
        "ATTACH DATABASE 'test.db' AS external",
        "SELECT * FROM documents",
        "SELECT * FROM messages",
        "SELECT * FROM sqlite_master",
        "SELECT * FROM sqlite_schema",
        "SELECT * FROM main.revenue",
        "SELECT * FROM revenue; DROP TABLE revenue",
        "SELECT load_extension('test') FROM revenue",
        "SELECT randomblob(1000000) FROM revenue",
        "SELECT * FROM pragma_table_info('revenue')",
        "SELECT 1",
        "WITH RECURSIVE t(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM t) SELECT * FROM t",
        "WITH revenue AS (SELECT * FROM customers) SELECT * FROM revenue",
        "",
    ],
)
def test_unsafe_queries(sql):
    with pytest.raises(UnsafeSQLError):
        validate_sql(sql)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM revenue",
        "SELECT COUNT(*) FROM customers",
        "SELECT SUM(amount_paise) FROM expenses",
        "SELECT AVG(amount_paise) FROM transactions",
        "SELECT name FROM departments ORDER BY name",
        "SELECT COUNT(*) FROM risk_events WHERE status = 'open'",
        "WITH totals AS "
        "(SELECT SUM(amount_paise) AS total FROM revenue) "
        "SELECT * FROM totals",
    ],
)
def test_safe_queries(sql):
    assert validate_sql(sql)


def test_readonly_execution(client):
    result = execute_readonly_sql("SELECT COUNT(*) AS total FROM customers")

    assert result["rows"] == [[300]]


def test_result_limit(client):
    result = execute_readonly_sql("SELECT * FROM transactions")

    assert result["row_count"] == 500
    assert result["truncated"] is True


def test_empty_result(client):
    result = execute_readonly_sql("SELECT * FROM customers WHERE id = -1")

    assert result["rows"] == []
    assert result["row_count"] == 0


def test_rejected_query_api(client):
    response = client.post(
        "/api/sql/execute",
        json={"sql": "DROP TABLE revenue"},
    )

    assert response.status_code == 400


def test_safe_query_api(client):
    response = client.post(
        "/api/sql/execute",
        json={"sql": "SELECT COUNT(*) AS total FROM revenue"},
    )

    assert response.status_code == 200
    assert response.json()["rows"] == [[1440]]


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT COUNT(*) FROM expenses "
        "WHERE amount_paise > 50000 AND receipt_available = 0",
        "SELECT COUNT(*) FROM expenses WHERE approved = 0 OR receipt_available = 0",
        "SELECT COUNT(*) FROM expenses WHERE NOT approved = 1",
    ],
)
def test_logical_operators(client, sql):
    result = execute_readonly_sql(sql)

    assert result["row_count"] == 1
    assert isinstance(result["rows"][0][0], int)
