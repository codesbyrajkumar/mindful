import pytest

from backend.agents.orchestrator import (
    WorkflowOrchestrator,
)
from backend.agents.planner import build_plan
from backend.agents.router import (
    Intent,
    classify_intent,
)
from backend.agents.schemas import (
    AgentName,
    AgentResult,
    WorkflowRequest,
)


class FakeAgent:
    def __init__(self, name):
        self.name = name

    def run(self, context, tool_limit=None):
        context.reserve_tool_call()

        return AgentResult(
            agent=self.name,
            answer=f"{self.name.value} completed",
        )


def fake_factory(
    name,
    gateway=None,
    registry=None,
):
    return FakeAgent(name)


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        (
            "Explain the expense policy",
            Intent.RESEARCH,
        ),
        (
            "How many customers do we have?",
            Intent.ANALYTICS,
        ),
        (
            "Show monthly revenue",
            Intent.ANALYTICS,
        ),
        (
            "Find missing receipts",
            Intent.COMPLIANCE,
        ),
        (
            "Audit expense violations",
            Intent.COMPLIANCE,
        ),
        (
            "Generate a report on revenue",
            Intent.REPORT,
        ),
        (
            "Compare policy with actual database records",
            Intent.MULTI_AGENT,
        ),
        (
            "Hello",
            Intent.RESEARCH,
        ),
    ],
)
def test_intent_classification(question, expected):
    assert classify_intent(question) == expected


@pytest.mark.parametrize(
    ("agent", "expected"),
    [
        (
            AgentName.RESEARCH,
            Intent.RESEARCH,
        ),
        (
            AgentName.DATA_ANALYST,
            Intent.ANALYTICS,
        ),
        (
            AgentName.COMPLIANCE,
            Intent.COMPLIANCE,
        ),
        (
            AgentName.REPORT,
            Intent.REPORT,
        ),
    ],
)
def test_manual_routing(agent, expected):
    assert (
        classify_intent(
            "Test question",
            agent,
        )
        == expected
    )


@pytest.mark.parametrize(
    "intent",
    list(Intent),
)
def test_plan_budget(intent):
    plan = build_plan(
        "Test question",
        intent,
    )

    assert plan.total_tool_limit <= 5
    assert len(plan.steps) >= 1


def test_research_plan():
    plan = build_plan(
        "Explain policy",
        Intent.RESEARCH,
    )

    assert plan.steps[0].agent == AgentName.RESEARCH


def test_financial_report_plan():
    plan = build_plan(
        "Generate a report on revenue",
        Intent.REPORT,
    )

    assert [step.agent for step in plan.steps] == [
        AgentName.DATA_ANALYST,
        AgentName.REPORT,
    ]


def test_compliance_report_plan():
    plan = build_plan(
        "Generate a report on compliance",
        Intent.REPORT,
    )

    assert [step.agent for step in plan.steps] == [
        AgentName.COMPLIANCE,
        AgentName.REPORT,
    ]


def test_multi_agent_plan():
    plan = build_plan(
        "Compare policy and database",
        Intent.MULTI_AGENT,
    )

    assert len(plan.steps) == 2


def test_reduced_tool_budget():
    plan = build_plan(
        "Generate a report on revenue",
        Intent.REPORT,
        max_tool_calls=1,
    )

    assert plan.total_tool_limit == 1


def test_invalid_plan_budget():
    with pytest.raises(ValueError):
        build_plan(
            "Test",
            Intent.RESEARCH,
            max_tool_calls=6,
        )


def test_single_agent_workflow():
    engine = WorkflowOrchestrator(
        agent_factory=fake_factory,
    )

    response = engine.run(
        WorkflowRequest(
            question="How many customers?",
        )
    )

    assert response.status == "completed"
    assert response.intent == "analytics"
    assert response.agents == [
        AgentName.DATA_ANALYST,
    ]


def test_multi_agent_workflow():
    engine = WorkflowOrchestrator(
        agent_factory=fake_factory,
    )

    response = engine.run(
        WorkflowRequest(
            question=("Compare policy with actual database records"),
        )
    )

    assert response.status == "completed"
    assert len(response.results) == 2
    assert response.usage["tool_calls"] == 2


def test_report_workflow():
    engine = WorkflowOrchestrator(
        agent_factory=fake_factory,
    )

    response = engine.run(
        WorkflowRequest(
            question="Generate a report on revenue",
        )
    )

    assert response.status == "completed"
    assert response.agents[-1] == AgentName.REPORT


def test_manual_agent_workflow():
    engine = WorkflowOrchestrator(
        agent_factory=fake_factory,
    )

    response = engine.run(
        WorkflowRequest(
            question="Test",
            agent=AgentName.COMPLIANCE,
        )
    )

    assert response.intent == "compliance"


def test_blank_question():
    engine = WorkflowOrchestrator(
        agent_factory=fake_factory,
    )

    with pytest.raises(ValueError):
        engine.run(
            WorkflowRequest(
                question="   ",
            )
        )


def test_partial_status():
    engine = WorkflowOrchestrator()

    results = [
        AgentResult(
            agent=AgentName.RESEARCH,
            answer="Research completed",
        ),
        AgentResult(
            agent=AgentName.DATA_ANALYST,
            answer="Analysis failed",
            status="failed",
        ),
    ]

    assert (
        engine.determine_status(
            results,
            2,
        )
        == "partial"
    )


def test_failed_status():
    engine = WorkflowOrchestrator()

    assert (
        engine.determine_status(
            [],
            1,
        )
        == "failed"
    )


def test_insufficient_evidence_status():
    engine = WorkflowOrchestrator()

    results = [
        AgentResult(
            agent=AgentName.RESEARCH,
            answer="No evidence",
            status="insufficient_evidence",
        ),
    ]

    assert (
        engine.determine_status(
            results,
            1,
        )
        == "insufficient_evidence"
    )


def test_combined_answer():
    engine = WorkflowOrchestrator()

    results = [
        AgentResult(
            agent=AgentName.RESEARCH,
            answer="Policy findings",
        ),
        AgentResult(
            agent=AgentName.DATA_ANALYST,
            answer="Database findings",
        ),
    ]

    answer = engine.build_answer(results)

    assert "Policy findings" in answer
    assert "Database findings" in answer
