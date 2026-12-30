import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from backend.sql.schema import ALLOWED_TABLES


class UnsafeSQLError(ValueError):
    pass


ALLOWED_FUNCTIONS = frozenset(
    {
        "COUNT",
        "SUM",
        "AVG",
        "MIN",
        "MAX",
        "ABS",
        "ROUND",
        "COALESCE",
        "NULLIF",
        "LOWER",
        "UPPER",
        "LENGTH",
        "SUBSTRING",
        "SUBSTR",
        "DATE",
        "DATETIME",
        "TIME",
        "STRFTIME",
        "TIME_TO_STR",
        "CAST",
        "IF",
        "CASE",
        "TRIM",
        "REPLACE",
        "TOTAL",
        "AND",
        "OR",
        "NOT",
    }
)


BLOCKED_NODES = frozenset(
    {
        "Insert",
        "Update",
        "Delete",
        "Create",
        "Drop",
        "Alter",
        "Command",
        "Pragma",
        "Transaction",
        "Commit",
        "Rollback",
        "Attach",
        "Detach",
        "Merge",
        "Copy",
        "Into",
        "Grant",
        "Revoke",
        "Set",
        "Use",
    }
)


def validate_sql(sql: str) -> str:
    if not sql.strip():
        raise UnsafeSQLError("SQL cannot be empty")

    if len(sql) > 12000:
        raise UnsafeSQLError("SQL exceeds maximum length")

    try:
        statements = sqlglot.parse(
            sql,
            read="sqlite",
        )

    except ParseError as exc:
        raise UnsafeSQLError("Invalid SQL syntax") from exc

    if len(statements) != 1:
        raise UnsafeSQLError("Exactly one SQL statement is required")

    tree = statements[0]

    if not isinstance(tree, exp.Select):
        raise UnsafeSQLError("Only SELECT queries are permitted")

    if any(node.__class__.__name__ in BLOCKED_NODES for node in tree.walk()):
        raise UnsafeSQLError("Forbidden SQL operation detected")

    for cte in tree.find_all(exp.CTE):
        if cte.alias_or_name.lower() in ALLOWED_TABLES:
            raise UnsafeSQLError("CTE cannot shadow an authorized table")

    cte_names = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}

    for with_node in tree.find_all(exp.With):
        if with_node.args.get("recursive"):
            raise UnsafeSQLError("Recursive queries are not permitted")

    physical_tables = set()

    for table in tree.find_all(exp.Table):
        if table.db or table.catalog:
            raise UnsafeSQLError("Qualified database access is forbidden")

        if not isinstance(table.this, exp.Identifier):
            raise UnsafeSQLError("Table-valued functions are forbidden")

        name = table.name.lower()

        if name in cte_names:
            continue

        if name not in ALLOWED_TABLES:
            raise UnsafeSQLError(f"Unauthorized table: {name}")

        physical_tables.add(name)

    if not physical_tables:
        raise UnsafeSQLError("Query must reference an authorized business table")

    for function in tree.find_all(exp.Func):
        name = (
            function.name.upper()
            if isinstance(function, exp.Anonymous)
            else function.sql_name().upper()
        )

        if name not in ALLOWED_FUNCTIONS:
            raise UnsafeSQLError(f"Unauthorized SQL function: {name}")

    return tree.sql(dialect="sqlite")
