from dataclasses import dataclass, field
from time import monotonic

from backend.config import get_settings


class BudgetExceededError(RuntimeError):
    pass


@dataclass
class WorkflowBudget:
    max_requests: int
    max_tokens: int
    max_seconds: float
    requests: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    started_at: float = field(default_factory=monotonic)

    @classmethod
    def from_settings(cls):
        settings = get_settings()

        return cls(
            max_requests=settings.max_ai_requests,
            max_tokens=settings.max_workflow_tokens,
            max_seconds=settings.workflow_timeout,
        )

    @property
    def total_tokens(self):
        return self.input_tokens + self.output_tokens

    @property
    def remaining_tokens(self):
        return max(0, self.max_tokens - self.total_tokens)

    @property
    def remaining_seconds(self):
        return max(
            0.0,
            self.max_seconds - (monotonic() - self.started_at),
        )

    def reserve_request(self, input_tokens, output_tokens):
        if self.requests >= self.max_requests:
            raise BudgetExceededError("Request budget exhausted")

        if self.remaining_seconds <= 0:
            raise BudgetExceededError("Workflow timeout exceeded")

        if input_tokens + output_tokens > self.remaining_tokens:
            raise BudgetExceededError("Token budget exhausted")

        self.requests += 1

    def record_usage(self, input_tokens, output_tokens):
        self.input_tokens += max(0, input_tokens)
        self.output_tokens += max(0, output_tokens)

    def snapshot(self):
        return {
            "requests": self.requests,
            "max_requests": self.max_requests,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "remaining_tokens": self.remaining_tokens,
            "remaining_seconds": round(self.remaining_seconds, 3),
        }
