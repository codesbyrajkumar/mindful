import json

from backend.agents.schemas import WorkflowResponse
from backend.database import get_app_connection


def save_execution(
    response: WorkflowResponse,
    conversation_id: str | None = None,
) -> None:
    usage = response.usage

    with get_app_connection() as connection:
        connection.execute(
            """
            INSERT INTO executions (
                id,
                conversation_id,
                query,
                intent,
                agents,
                status,
                tool_calls,
                ai_requests,
                input_tokens,
                output_tokens,
                latency_ms,
                result,
                completed_at
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                CURRENT_TIMESTAMP
            )
            """,
            (
                response.execution_id,
                conversation_id,
                response.question,
                response.intent,
                json.dumps([agent.value for agent in response.agents]),
                response.status,
                usage.get("tool_calls", 0),
                usage.get("requests", 0),
                usage.get("input_tokens", 0),
                usage.get("output_tokens", 0),
                response.latency_ms,
                response.model_dump_json(),
            ),
        )

        for trace in response.traces:
            connection.execute(
                """
                INSERT INTO tool_traces (
                    id,
                    execution_id,
                    step,
                    agent,
                    tool,
                    arguments,
                    result,
                    status,
                    latency_ms,
                    error
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    trace.id,
                    response.execution_id,
                    trace.step,
                    trace.agent.value,
                    trace.tool.value,
                    json.dumps(trace.arguments),
                    json.dumps(trace.result),
                    trace.status,
                    trace.latency_ms,
                    trace.error,
                ),
            )

        for result in response.results:
            report = result.data.get("report")

            if isinstance(report, dict):
                report_id = report.get("report_id")

                if report_id:
                    connection.execute(
                        """
                        UPDATE reports
                        SET execution_id = ?
                        WHERE id = ?
                        """,
                        (
                            response.execution_id,
                            report_id,
                        ),
                    )


def list_executions(
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                conversation_id,
                query,
                intent,
                agents,
                status,
                tool_calls,
                ai_requests,
                input_tokens,
                output_tokens,
                latency_ms,
                created_at,
                completed_at
            FROM executions
            ORDER BY created_at DESC, rowid DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

    executions = []

    for row in rows:
        item = dict(row)
        item["agents"] = json.loads(item["agents"])
        executions.append(item)

    return executions


def get_execution(
    execution_id: str,
) -> WorkflowResponse | None:
    with get_app_connection() as connection:
        row = connection.execute(
            """
            SELECT result
            FROM executions
            WHERE id = ?
            """,
            (execution_id,),
        ).fetchone()

    if row is None or row["result"] is None:
        return None

    return WorkflowResponse.model_validate_json(row["result"])


def get_execution_traces(
    execution_id: str,
) -> list[dict]:
    with get_app_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM tool_traces
            WHERE execution_id = ?
            ORDER BY step
            """,
            (execution_id,),
        ).fetchall()

    traces = []

    for row in rows:
        item = dict(row)

        item["arguments"] = json.loads(item["arguments"] or "{}")

        item["result"] = json.loads(item["result"] or "null")

        traces.append(item)

    return traces


def execution_summary() -> dict:
    with get_app_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total_executions,
                SUM(
                    CASE WHEN status = 'completed'
                    THEN 1 ELSE 0 END
                ) AS completed,
                SUM(
                    CASE WHEN status = 'partial'
                    THEN 1 ELSE 0 END
                ) AS partial,
                SUM(
                    CASE WHEN status = 'failed'
                    THEN 1 ELSE 0 END
                ) AS failed,
                SUM(
                    CASE WHEN status = 'insufficient_evidence'
                    THEN 1 ELSE 0 END
                ) AS insufficient_evidence,
                COALESCE(SUM(tool_calls), 0) AS tool_calls,
                COALESCE(SUM(ai_requests), 0) AS ai_requests,
                COALESCE(SUM(input_tokens), 0) AS input_tokens,
                COALESCE(SUM(output_tokens), 0) AS output_tokens,
                COALESCE(AVG(latency_ms), 0) AS average_latency_ms
            FROM executions
            """
        ).fetchone()

    summary = {
        key: value if value is not None else 0 for key, value in dict(row).items()
    }

    total = summary["total_executions"]

    summary["completion_rate"] = summary["completed"] / total if total else 0.0

    return summary
