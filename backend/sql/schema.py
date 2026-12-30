from backend.database import get_business_connection

ALLOWED_TABLES = frozenset(
    {
        "departments",
        "customers",
        "revenue",
        "expenses",
        "transactions",
        "risk_events",
    }
)


def inspect_database_schema() -> dict:
    schema = {}

    with get_business_connection() as connection:
        for table in sorted(ALLOWED_TABLES):
            columns = connection.execute(f'PRAGMA table_info("{table}")').fetchall()

            foreign_keys = connection.execute(
                f'PRAGMA foreign_key_list("{table}")'
            ).fetchall()

            schema[table] = {
                "columns": [
                    {
                        "name": column["name"],
                        "type": column["type"],
                        "primary_key": bool(column["pk"]),
                        "nullable": not bool(column["notnull"]),
                    }
                    for column in columns
                ],
                "foreign_keys": [
                    {
                        "column": key["from"],
                        "references_table": key["table"],
                        "references_column": key["to"],
                    }
                    for key in foreign_keys
                ],
            }

    return schema
