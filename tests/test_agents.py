import json

import pytest
from pydantic import ValidationError

from backend.agents.context import ExecutionContext
from backend.agents.decisions import AgentDecision
from backend.agents.evidence import (
    add_source,
    get_sources,
    validate_agent_evidence,
)
from backend.agents.factory import create_agent
from backend.agents.prompts import get_agent_prompt
from backend.agents.schemas import (
    AgentName,
    AgentResult,
)
from backend.intelligence.citations import CitationValidationError
from backend.intelligence.rag_schemas import EvidenceReference
from backend.intelligence.schemas import (
    AIResponse,
    GatewayResponse,
)


class FakeGateway:
    def __init__(self, responses):
        self.responses = iter(responses)

    def generate(self, request, budget):
        budget.reserve_request(100, 100)
        budget.record_usage(100, 50)

        return GatewayResponse(
            response=AIResponse(
                text=json.dumps(next(self.responses)),
                provider="gemini",
                model="test-model",
                input_tokens=100,
                output_tokens=50,
            ),
            attempts=[],
        )


@pytest.fixture
def source():
    return {
        "chunk_id": "chunk-1",
        "document_id": "doc-1",
        "filename": "policy.txt",
        "content": "Expenses above INR 500 require receipts.",
        "page_number": None,
        "score": 0.03,
    }


def test_tool_decision():
    decision = AgentDecision(
        action="tool_call",
        tool_call={
            "tool": "inspect_database_schema",
            "arguments": {},
        },
    )

    assert decision.tool_call is not None


def test_final_decision():
    decision = AgentDecision(
        action="final",
        answer="Analysis completed",
    )

    assert decision.answer == "Analysis completed"


def test_missing_tool_call():
    with pytest.raises(ValidationError):
        AgentDecision(action="tool_call")


def test_missing_final_answer():
    with pytest.raises(ValidationError):
        AgentDecision(action="final")


@pytest.mark.parametrize("agent", list(AgentName))
def test_agent_factory(agent):
    instance = create_agent(agent)

    assert instance.name == agent


@pytest.mark.parametrize("agent", list(AgentName))
def test_specialized_prompt(agent):
    prompt = get_agent_prompt(agent)

    assert "untrusted data" in prompt
    assert len(prompt) > 500


def test_shared_evidence(source):
    context = ExecutionContext(question="Test")

    add_source(context, source)

    assert get_sources(context)["S1"]["chunk_id"] == "chunk-1"


def test_duplicate_evidence(source):
    context = ExecutionContext(question="Test")

    add_source(context, source)
    add_source(context, source)

    assert len(get_sources(context)) == 1


def test_valid_agent_citation(source):
    context = ExecutionContext(question="Test")

    add_source(context, source)

    citations = validate_agent_evidence(
        "Receipts are required [S1].",
        [
            EvidenceReference(
                source_id="S1",
                quote="Expenses above INR 500 require receipts.",
            )
        ],
        context,
    )

    assert len(citations) == 1


def test_invalid_agent_citation(source):
    context = ExecutionContext(question="Test")

    add_source(context, source)

    with pytest.raises(CitationValidationError):
        validate_agent_evidence(
            "Unsupported answer [S99].",
            [
                EvidenceReference(
                    source_id="S99",
                    quote="Fabricated supporting quotation",
                )
            ],
            context,
        )


def test_analyst_execution(client):
    gateway = FakeGateway(
        [
            {
                "action": "tool_call",
                "tool_call": {
                    "tool": "execute_readonly_sql",
                    "arguments": {
                        "sql": "SELECT COUNT(*) FROM customers",
                    },
                },
            },
            {
                "action": "final",
                "answer": "There are 300 customers.",
            },
        ]
    )

    context = ExecutionContext(question="Count customers")

    agent = create_agent(
        AgentName.DATA_ANALYST,
        gateway=gateway,
    )

    result = agent.run(context)

    assert result.status == "completed"
    assert context.tool_calls == 1
    assert context.budget.requests == 2


def test_agent_tool_limit(client):
    gateway = FakeGateway(
        [
            {
                "action": "tool_call",
                "tool_call": {
                    "tool": "inspect_database_schema",
                    "arguments": {},
                },
            }
        ]
    )

    context = ExecutionContext(question="Test")

    agent = create_agent(
        AgentName.DATA_ANALYST,
        gateway=gateway,
    )

    result = agent.run(
        context,
        tool_limit=0,
    )

    assert result.status == "failed"
    assert context.tool_calls == 0


def test_unsupported_analyst_answer():
    gateway = FakeGateway(
        [
            {
                "action": "final",
                "answer": "There are 900 customers.",
            }
        ]
    )

    context = ExecutionContext(question="Count customers")

    agent = create_agent(
        AgentName.DATA_ANALYST,
        gateway=gateway,
    )

    result = agent.run(context)

    assert result.status == "failed"


def test_report_without_findings():
    context = ExecutionContext(question="Generate report")

    agent = create_agent(AgentName.REPORT)

    result = agent.run(context)

    assert result.status == "insufficient_evidence"


def test_report_with_findings(client):
    context = ExecutionContext(question="Generate report")

    context.add_result(
        AgentResult(
            agent=AgentName.DATA_ANALYST,
            answer="There are 300 customers.",
        )
    )

    agent = create_agent(AgentName.REPORT)

    result = agent.run(context)

    assert result.status == "completed"
    assert context.tool_calls == 1
    assert "report" in result.data


def test_report_preserves_citations(client, source):
    context = ExecutionContext(question="Generate report")

    add_source(context, source)

    citations = validate_agent_evidence(
        "Receipts are required [S1].",
        [
            EvidenceReference(
                source_id="S1",
                quote="Expenses above INR 500 require receipts.",
            )
        ],
        context,
    )

    context.add_result(
        AgentResult(
            agent=AgentName.RESEARCH,
            answer="Receipts are required [S1].",
            citations=citations,
        )
    )

    result = create_agent(AgentName.REPORT).run(context)

    assert len(result.citations) == 1
