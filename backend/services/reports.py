import json
from pathlib import Path

from backend.config import get_settings
from backend.database import get_app_connection


def list_reports(
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                execution_id,
                title,
                citations,
                created_at
            FROM reports
            ORDER BY created_at DESC, rowid DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

    reports = []

    for row in rows:
        item = dict(row)

        citations = json.loads(item.pop("citations") or "[]")

        item["citation_count"] = len(citations)

        reports.append(item)

    return reports


def get_report(report_id: str) -> dict | None:
    with get_app_connection() as connection:
        row = connection.execute(
            """
            SELECT
                id,
                execution_id,
                title,
                content,
                citations,
                created_at
            FROM reports
            WHERE id = ?
            """,
            (report_id,),
        ).fetchone()

    if row is None:
        return None

    report = dict(row)

    report["citations"] = json.loads(report["citations"] or "[]")

    return report


def get_report_path(
    report_id: str,
) -> Path | None:
    with get_app_connection() as connection:
        row = connection.execute(
            """
            SELECT file_path
            FROM reports
            WHERE id = ?
            """,
            (report_id,),
        ).fetchone()

    if row is None or not row["file_path"]:
        return None

    root = get_settings().report_dir.resolve()
    path = Path(row["file_path"]).resolve()

    if not path.is_relative_to(root):
        return None

    if path.suffix.lower() != ".md":
        return None

    if not path.is_file():
        return None

    return path
