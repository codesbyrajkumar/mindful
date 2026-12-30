from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from backend.services.reports import (
    get_report,
    get_report_path,
    list_reports,
)

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"],
)


@router.get("")
def reports(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return list_reports(
        limit=limit,
        offset=offset,
    )


@router.get("/{report_id}")
def report_details(report_id: str):
    report = get_report(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    return report


@router.get("/{report_id}/download")
def download_report(report_id: str):
    path = get_report_path(report_id)

    if path is None:
        raise HTTPException(
            status_code=404,
            detail="Report file not found",
        )

    return FileResponse(
        path=path,
        media_type="text/markdown",
        filename=f"mindful-report-{report_id}.md",
    )
