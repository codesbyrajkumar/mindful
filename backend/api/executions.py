from fastapi import APIRouter, HTTPException, Query

from backend.services.executions import (
    execution_summary,
    get_execution,
    get_execution_traces,
    list_executions,
)

router = APIRouter(
    prefix="/api/executions",
    tags=["Executions"],
)


@router.get("")
def executions(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return list_executions(
        limit=limit,
        offset=offset,
    )


@router.get("/summary")
def summary():
    return execution_summary()


@router.get("/{execution_id}")
def execution_details(execution_id: str):
    execution = get_execution(execution_id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found",
        )

    return execution


@router.get("/{execution_id}/traces")
def execution_traces(execution_id: str):
    if get_execution(execution_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found",
        )

    return get_execution_traces(execution_id)
