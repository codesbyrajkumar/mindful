import json
from uuid import uuid4

from backend.config import get_settings
from backend.database import get_app_connection
from backend.tools.schemas import GenerateReportInput


def generate_report(
    arguments: GenerateReportInput,
) -> dict:
    settings = get_settings()
    settings.prepare_directories()

    report_id = str(uuid4())
    filename = f"{report_id}.md"
    path = settings.report_dir / filename

    content = f"# {arguments.title}\n\n{arguments.content}\n"

    if arguments.citations:
        content += "\n## Sources\n\n"

        for citation in arguments.citations:
            filename_label = citation.get(
                "filename",
                "Unknown source",
            )

            page = citation.get("page_number")

            page_label = f", page {page}" if page is not None else ""

            content += f"- {filename_label}{page_label}\n"

    path.write_text(content, encoding="utf-8")

    try:
        with get_app_connection() as connection:
            connection.execute(
                """
                INSERT INTO reports (
                    id, title, content,
                    citations, file_path
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    report_id,
                    arguments.title,
                    content,
                    json.dumps(arguments.citations),
                    str(path),
                ),
            )

    except Exception:
        path.unlink(missing_ok=True)
        raise

    return {
        "report_id": report_id,
        "title": arguments.title,
        "format": "markdown",
        "filename": filename,
        "citation_count": len(arguments.citations),
        "size_bytes": path.stat().st_size,
    }
