from uuid import uuid4

import pytest

from backend.agents.schemas import (
    AgentName,
    AgentResult,
    WorkflowResponse,
)
from backend.api import agents
from backend.database import get_app_connection
from backend.services.executions import (
    get_execution,
    save_execution,
)
from backend.tools.reports import generate_report
from backend.tools.schemas import GenerateReportInput


class FakeOrchestrator:
    def run(self, request):
        return WorkflowResponse(
            execution_id=str(uuid4()),
            question=request.question,
            intent="analytics",
            agents=[AgentName.DATA_ANALYST],
            status="completed",
            answer="There are 300 customers.",
            results=[
                AgentResult(
                    agent=AgentName.DATA_ANALYST,
                    answer="There are 300 customers.",
                )
            ],
            traces=[],
            usage={
                "requests": 3,
                "tool_calls": 2,
                "input_tokens": 200,
                "output_tokens": 50,
                "total_tokens": 250,
            },
            latency_ms=100.0,
        )


@pytest.fixture
def workflow_client(client, monkeypatch):
    monkeypatch.setattr(
        agents,
        "get_orchestrator",
        lambda: FakeOrchestrator(),
    )

    return client


def create_execution(client):
    response = client.post(
        "/api/agents/run",
        json={
            "question": "How many customers?",
        },
    )

    assert response.status_code == 200

    return response.json()


def create_test_report():
    return generate_report(
        GenerateReportInput(
            title="Test report",
            content="Verified findings.",
            citations=[],
        )
    )


def test_list_agents(client):
    response = client.get("/api/agents")

    assert response.status_code == 200
    assert len(response.json()) == 4


def test_agent_catalogue_tools(client):
    response = client.get("/api/agents")

    for agent in response.json():
        assert agent["tools"]


def test_run_agent(workflow_client):
    result = create_execution(workflow_client)

    assert result["status"] == "completed"
    assert result["intent"] == "analytics"


def test_execution_persisted(workflow_client):
    result = create_execution(workflow_client)

    saved = get_execution(result["execution_id"])

    assert saved is not None
    assert saved.answer == result["answer"]


def test_execution_list(workflow_client):
    create_execution(workflow_client)

    response = workflow_client.get("/api/executions")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_execution_details(workflow_client):
    result = create_execution(workflow_client)

    response = workflow_client.get(f"/api/executions/{result['execution_id']}")

    assert response.status_code == 200
    assert response.json()["answer"] == result["answer"]


def test_execution_traces(workflow_client):
    result = create_execution(workflow_client)

    response = workflow_client.get(f"/api/executions/{result['execution_id']}/traces")

    assert response.status_code == 200
    assert response.json() == []


def test_execution_summary(workflow_client):
    create_execution(workflow_client)

    response = workflow_client.get("/api/executions/summary")

    result = response.json()

    assert result["total_executions"] == 1
    assert result["completed"] == 1
    assert result["completion_rate"] == 1.0
    assert result["ai_requests"] == 3


def test_empty_execution_summary(client):
    response = client.get("/api/executions/summary")

    assert response.json()["total_executions"] == 0
    assert response.json()["completion_rate"] == 0


def test_execution_not_found(client):
    response = client.get("/api/executions/nonexistent")

    assert response.status_code == 404


def test_traces_not_found(client):
    response = client.get("/api/executions/nonexistent/traces")

    assert response.status_code == 404


def test_invalid_execution_limit(client):
    response = client.get("/api/executions?limit=101")

    assert response.status_code == 422


def test_blank_agent_question(workflow_client):
    response = workflow_client.post(
        "/api/agents/run",
        json={"question": "   "},
    )

    assert response.status_code == 422


def test_invalid_agent(workflow_client):
    response = workflow_client.post(
        "/api/agents/run",
        json={
            "question": "Test",
            "agent": "unknown",
        },
    )

    assert response.status_code == 422


def test_empty_reports(client):
    response = client.get("/api/reports")

    assert response.status_code == 200
    assert response.json() == []


def test_report_not_found(client):
    response = client.get("/api/reports/nonexistent")

    assert response.status_code == 404


def test_report_download_not_found(client):
    response = client.get("/api/reports/nonexistent/download")

    assert response.status_code == 404


def test_report_catalogue(client):
    report = create_test_report()

    response = client.get("/api/reports")

    assert response.status_code == 200
    assert response.json()[0]["id"] == report["report_id"]


def test_report_details(client):
    report = create_test_report()

    response = client.get(f"/api/reports/{report['report_id']}")

    assert response.status_code == 200
    assert "Verified findings." in response.json()["content"]


def test_report_download(client):
    report = create_test_report()

    response = client.get(f"/api/reports/{report['report_id']}/download")

    assert response.status_code == 200
    assert "Verified findings." in response.text


def test_report_path_security(client, tmp_path):
    report = create_test_report()

    outside = tmp_path / "private.md"

    outside.write_text(
        "Private content",
        encoding="utf-8",
    )

    with get_app_connection() as connection:
        connection.execute(
            """
            UPDATE reports
            SET file_path = ?
            WHERE id = ?
            """,
            (
                str(outside),
                report["report_id"],
            ),
        )

    response = client.get(f"/api/reports/{report['report_id']}/download")

    assert response.status_code == 404


def test_report_execution_link(client):
    report = create_test_report()

    execution_id = str(uuid4())

    response = WorkflowResponse(
        execution_id=execution_id,
        question="Generate report",
        intent="report",
        agents=[AgentName.REPORT],
        status="completed",
        answer="Report generated.",
        results=[
            AgentResult(
                agent=AgentName.REPORT,
                answer="Report generated.",
                data={"report": report},
            )
        ],
        traces=[],
        usage={
            "requests": 0,
            "tool_calls": 1,
            "input_tokens": 0,
            "output_tokens": 0,
        },
        latency_ms=10.0,
    )

    save_execution(response)

    result = client.get(f"/api/reports/{report['report_id']}").json()

    assert result["execution_id"] == execution_id
