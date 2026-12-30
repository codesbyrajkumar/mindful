from dataclasses import dataclass, field
from time import perf_counter
from uuid import uuid4

from backend.agents.schemas import (
    AgentResult,
    ToolTrace,
)
from backend.config import get_settings
from backend.intelligence.budget import (
    BudgetExceededError,
    WorkflowBudget,
)


class ToolBudgetExceededError(RuntimeError):
    pass


@dataclass
class ExecutionContext:
    question: str
    execution_id: str = field(default_factory=lambda: str(uuid4()))
    budget: WorkflowBudget = field(default_factory=WorkflowBudget.from_settings)
    max_tool_calls: int = field(default_factory=lambda: get_settings().max_tool_calls)
    tool_calls: int = 0
    traces: list[ToolTrace] = field(default_factory=list)
    results: list[AgentResult] = field(default_factory=list)
    shared_data: dict = field(default_factory=dict)
    started_at: float = field(default_factory=perf_counter)

    def __post_init__(self):
        if not 1 <= self.max_tool_calls <= 5:
            raise ValueError("Invalid tool call limit")

    @property
    def remaining_tool_calls(self) -> int:
        return max(0, self.max_tool_calls - self.tool_calls)

    @property
    def latency_ms(self) -> float:
        return (perf_counter() - self.started_at) * 1000

    def check_deadline(self):
        if self.budget.remaining_seconds <= 0:
            raise BudgetExceededError("Workflow deadline exceeded")

    def reserve_tool_call(self) -> int:
        self.check_deadline()

        if self.remaining_tool_calls <= 0:
            raise ToolBudgetExceededError("Maximum workflow tool calls exceeded")

        self.tool_calls += 1

        return self.tool_calls

    def add_trace(self, trace: ToolTrace):
        self.traces.append(trace)

    def add_result(self, result: AgentResult):
        self.results.append(result)

    def snapshot(self) -> dict:
        return {
            **self.budget.snapshot(),
            "tool_calls": self.tool_calls,
            "max_tool_calls": self.max_tool_calls,
            "remaining_tool_calls": self.remaining_tool_calls,
            "latency_ms": round(self.latency_ms, 3),
        }
