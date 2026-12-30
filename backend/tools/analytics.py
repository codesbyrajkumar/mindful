from backend.sql.charts import generate_chart
from backend.sql.executor import execute_readonly_sql
from backend.sql.schema import inspect_database_schema
from backend.sql.statistics import calculate_statistics
from backend.tools.schemas import (
    ChartInput,
    ExecuteSQLInput,
    InspectSchemaInput,
    StatisticsInput,
)


def inspect_schema(
    arguments: InspectSchemaInput,
) -> dict:
    return inspect_database_schema()


def execute_sql(
    arguments: ExecuteSQLInput,
) -> dict:
    return execute_readonly_sql(arguments.sql)


def validate_rows(
    columns: list[str],
    rows: list[list],
):
    if len(set(columns)) != len(columns):
        raise ValueError("Duplicate column names")

    for row in rows:
        if len(row) != len(columns):
            raise ValueError("Row length does not match column count")

        for value in row:
            if value is not None and not isinstance(
                value,
                (str, int, float, bool),
            ):
                raise ValueError("Unsupported cell value")


def statistics_tool(
    arguments: StatisticsInput,
) -> dict:
    validate_rows(
        arguments.columns,
        arguments.rows,
    )

    return calculate_statistics(
        arguments.columns,
        arguments.rows,
    )


def chart_tool(
    arguments: ChartInput,
) -> dict:
    validate_rows(
        arguments.columns,
        arguments.rows,
    )

    return {
        "chart": generate_chart(
            arguments.columns,
            arguments.rows,
        )
    }
