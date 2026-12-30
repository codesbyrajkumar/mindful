import pytest

from backend.intelligence.budget import (
    BudgetExceededError,
    WorkflowBudget,
)
from backend.intelligence.gateway import (
    AIGateway,
    ProvidersUnavailableError,
    estimate_tokens,
)
from backend.intelligence.schemas import AIRequest, AIResponse


class FakeProvider:
    def __init__(
        self,
        name,
        fail=False,
        configured=True,
        text="READY",
    ):
        self.name = name
        self.model = "test-model"
        self.fail = fail
        self.configured = configured
        self.text = text
        self.calls = 0

    def generate(self, request, timeout):
        self.calls += 1

        if self.fail:
            raise RuntimeError("Provider unavailable")

        return AIResponse(
            text=self.text,
            provider=self.name,
            model=self.model,
            input_tokens=20,
            output_tokens=10,
            latency_ms=5,
        )


@pytest.fixture
def request_data():
    return AIRequest(
        system_prompt="You are an assistant.",
        user_prompt="Reply READY.",
        max_output_tokens=100,
    )


@pytest.fixture
def budget():
    return WorkflowBudget(
        max_requests=6,
        max_tokens=12000,
        max_seconds=90,
    )


def test_primary_success(request_data, budget):
    primary = FakeProvider("gemini")
    fallback = FakeProvider("groq")

    gateway = AIGateway([primary, fallback])
    result = gateway.generate(request_data, budget)

    assert result.response.provider == "gemini"
    assert primary.calls == 1
    assert fallback.calls == 0


def test_automatic_fallback(request_data, budget):
    primary = FakeProvider("gemini", fail=True)
    fallback = FakeProvider("groq")

    result = AIGateway([primary, fallback]).generate(
        request_data,
        budget,
    )

    assert result.response.provider == "groq"
    assert len(result.attempts) == 2
    assert result.attempts[0].status == "failed"
    assert result.attempts[1].status == "success"


def test_all_providers_fail(request_data, budget):
    providers = [
        FakeProvider("gemini", fail=True),
        FakeProvider("groq", fail=True),
    ]

    with pytest.raises(ProvidersUnavailableError):
        AIGateway(providers).generate(request_data, budget)


def test_unconfigured_provider(request_data, budget):
    primary = FakeProvider("gemini", configured=False)
    fallback = FakeProvider("groq")

    result = AIGateway([primary, fallback]).generate(
        request_data,
        budget,
    )

    assert result.response.provider == "groq"
    assert primary.calls == 0
    assert budget.requests == 1


def test_no_configured_providers(request_data, budget):
    providers = [
        FakeProvider("gemini", configured=False),
        FakeProvider("groq", configured=False),
    ]

    with pytest.raises(ProvidersUnavailableError):
        AIGateway(providers).generate(request_data, budget)

    assert budget.requests == 0


def test_request_budget():
    budget = WorkflowBudget(1, 12000, 90)

    budget.reserve_request(100, 100)

    with pytest.raises(BudgetExceededError):
        budget.reserve_request(100, 100)


def test_token_budget():
    budget = WorkflowBudget(6, 100, 90)

    with pytest.raises(BudgetExceededError):
        budget.reserve_request(80, 50)


def test_timeout_budget():
    budget = WorkflowBudget(6, 12000, 0)

    with pytest.raises(BudgetExceededError):
        budget.reserve_request(100, 100)


def test_usage_tracking(request_data, budget):
    gateway = AIGateway([FakeProvider("gemini")])

    gateway.generate(request_data, budget)

    assert budget.requests == 1
    assert budget.input_tokens == 20
    assert budget.output_tokens == 10
    assert budget.total_tokens == 30


def test_empty_response_fallback(request_data, budget):
    providers = [
        FakeProvider("gemini", text=""),
        FakeProvider("groq"),
    ]

    result = AIGateway(providers).generate(
        request_data,
        budget,
    )

    assert result.response.provider == "groq"


def test_json_response(request_data, budget):
    request_data.json_mode = True

    provider = FakeProvider(
        "gemini",
        text='{"answer": "READY"}',
    )

    result = AIGateway([provider]).generate(
        request_data,
        budget,
    )

    assert result.response.text == '{"answer": "READY"}'


def test_invalid_json_fallback(request_data, budget):
    request_data.json_mode = True

    providers = [
        FakeProvider("gemini", text="invalid"),
        FakeProvider("groq", text='{"answer": "READY"}'),
    ]

    result = AIGateway(providers).generate(
        request_data,
        budget,
    )

    assert result.response.provider == "groq"


def test_json_array_rejected(request_data, budget):
    request_data.json_mode = True

    provider = FakeProvider("gemini", text="[]")

    with pytest.raises(ProvidersUnavailableError):
        AIGateway([provider]).generate(request_data, budget)


def test_token_estimation():
    assert estimate_tokens("hello") == 3
    assert estimate_tokens("") == 1
    assert estimate_tokens("a") == 1
    assert estimate_tokens("abcd") == 2
    assert estimate_tokens("hello world") == 6
    assert estimate_tokens("₹") == 2


def test_budget_snapshot(budget):
    budget.reserve_request(100, 100)
    budget.record_usage(80, 20)

    snapshot = budget.snapshot()

    assert snapshot["requests"] == 1
    assert snapshot["total_tokens"] == 100
    assert snapshot["remaining_tokens"] == 11900


def test_failed_request_counted(request_data, budget):
    providers = [
        FakeProvider("gemini", fail=True),
        FakeProvider("groq"),
    ]

    AIGateway(providers).generate(request_data, budget)

    assert budget.requests == 2
    assert budget.total_tokens > 30
