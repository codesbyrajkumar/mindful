import sqlite3
from time import monotonic, perf_counter

from backend.config import get_settings
from backend.database import get_business_connection
from backend.security.sql import validate_sql
from backend.sql.schema import ALLOWED_TABLES


class SQLExecutionError(RuntimeError):
    pass


SQLITE_FUNCTIONS = frozenset(
    {
        "count",
        "sum",
        "avg",
        "min",
        "max",
        "abs",
        "round",
        "coalesce",
        "nullif",
        "lower",
        "upper",
        "length",
        "substr",
        "substring",
        "date",
        "datetime",
        "time",
        "strftime",
        "trim",
        "replace",
        "total",
        "like",
        "glob",
    }
)


def authorize(
    action,
    arg1,
    arg2,
    database,
    trigger,
):
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_READ:
        if not arg1 or arg1.lower() not in ALLOWED_TABLES:
            return sqlite3.SQLITE_DENY

        if database == "main":
            return sqlite3.SQLITE_OK

        if database is None and arg2 == "":
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    if action == sqlite3.SQLITE_FUNCTION:
        if arg2 and arg2.lower() in SQLITE_FUNCTIONS:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    return sqlite3.SQLITE_DENY


def execute_readonly_sql(sql: str) -> dict:
    settings = get_settings()

    validated_sql = validate_sql(sql)

    started = perf_counter()
    deadline = monotonic() + settings.sql_timeout

    row_limit = settings.max_sql_rows

    def progress_handler():
        return int(monotonic() >= deadline)

    with get_business_connection() as connection:
        connection.set_authorizer(authorize)
        connection.set_progress_handler(
            progress_handler,
            1000,
        )

        try:
            cursor = connection.execute(
                f"""
                SELECT *
                FROM ({validated_sql}) AS mindful_result
                LIMIT ?
                """,
                (row_limit + 1,),
            )

            columns = [column[0] for column in cursor.description]

            rows = cursor.fetchmany(row_limit + 1)

            truncated = len(rows) > row_limit

            records = [list(row) for row in rows[:row_limit]]

        except sqlite3.Error as exc:
            if monotonic() >= deadline:
                raise SQLExecutionError("SQL execution timed out") from exc

            raise SQLExecutionError("SQL execution failed or was denied") from exc

        finally:
            connection.set_progress_handler(None, 0)
            connection.set_authorizer(None)

    return {
        "sql": validated_sql,
        "columns": columns,
        "rows": records,
        "row_count": len(records),
        "truncated": truncated,
        "latency_ms": (perf_counter() - started) * 1000,
    }
