from fastapi import APIRouter, HTTPException

from backend.intelligence.budget import BudgetExceededError
from backend.intelligence.gateway import (
    ProvidersUnavailableError,
)
from backend.security.sql import UnsafeSQLError
from backend.sql.charts import generate_chart
from backend.sql.executor import (
    SQLExecutionError,
    execute_readonly_sql,
)
from backend.sql.intelligence import (
    UnanswerableQuestionError,
    get_sql_intelligence,
)
from backend.sql.schema import inspect_database_schema
from backend.sql.schemas import (
    DirectSQLRequest,
    SQLIntelligenceResponse,
    SQLRequest,
)
from backend.sql.statistics import (
    calculate_financial_metrics,
    calculate_statistics,
)

router = APIRouter(
    prefix="/api/sql",
    tags=["sql-intelligence"],
)


@router.get("/schema")
def database_schema():
    return inspect_database_schema()


@router.post("/execute")
def execute(request: DirectSQLRequest):
    try:
        result = execute_readonly_sql(request.sql)

    except (UnsafeSQLError, SQLExecutionError) as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    return {
        **result,
        "statistics": calculate_statistics(
            result["columns"],
            result["rows"],
        ),
        "chart": generate_chart(
            result["columns"],
            result["rows"],
        ),
    }


@router.post(
    "/ask",
    response_model=SQLIntelligenceResponse,
)
def ask(request: SQLRequest):
    try:
        return get_sql_intelligence().ask(request.question)

    except (
        UnsafeSQLError,
        SQLExecutionError,
        UnanswerableQuestionError,
        ValueError,
    ) as exc:
        raise HTTPException(
            status_code=400,
            detail="Question or generated query was rejected",
        ) from exc

    except (
        ProvidersUnavailableError,
        BudgetExceededError,
    ) as exc:
        raise HTTPException(
            status_code=503,
            detail="AI generation is currently unavailable",
        ) from exc


@router.get("/financial-summary")
def financial_summary():
    revenue = execute_readonly_sql(
        """
        SELECT COALESCE(SUM(amount_paise), 0)
        FROM revenue
        """
    )["rows"][0][0]

    expenses = execute_readonly_sql(
        """
        SELECT COALESCE(SUM(amount_paise), 0)
        FROM expenses
        """
    )["rows"][0][0]

    return calculate_financial_metrics(
        revenue,
        expenses,
    )
