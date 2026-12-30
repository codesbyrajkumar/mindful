from functools import lru_cache

from backend.agents.context import (
    ExecutionContext,
    ToolBudgetExceededError,
)
from backend.agents.factory import create_agent
from backend.agents.planner import build_plan
from backend.agents.router import classify_intent
from backend.agents.schemas import (
    AgentName,
    AgentResult,
    WorkflowRequest,
    WorkflowResponse,
)
from backend.intelligence.budget import BudgetExceededError


class WorkflowOrchestrator:
    def __init__(
        self,
        gateway=None,
        registry=None,
        agent_factory=None,
    ):
        self.gateway = gateway
        self.registry = registry

        self.agent_factory = (
            agent_factory if agent_factory is not None else create_agent
        )

    def determine_status(
        self,
        results: list[AgentResult],
        planned_count: int,
    ) -> str:
        if not results:
            return "failed"

        if len(results) == planned_count and all(
            result.status == "completed" for result in results
        ):
            return "completed"

        if all(result.status == "insufficient_evidence" for result in results):
            return "insufficient_evidence"

        if any(
            result.status
            in {
                "completed",
                "partial",
            }
            for result in results
        ):
            return "partial"

        return "failed"

    def build_answer(
        self,
        results: list[AgentResult],
    ) -> str:
        if not results:
            return "No agent findings are available."

        for result in reversed(results):
            if result.agent == AgentName.REPORT and result.status == "completed":
                return result.answer

        if len(results) == 1:
            return results[0].answer

        sections = []

        for result in results:
            heading = result.agent.value.replace(
                "_",
                " ",
            ).title()

            sections.append(
                f"## {heading}\n\nStatus: {result.status}\n\n{result.answer}"
            )

        return "\n\n".join(sections)

    def run(
        self,
        request: WorkflowRequest,
    ) -> WorkflowResponse:
        question = request.question.strip()

        if not question:
            raise ValueError("Question cannot be empty")

        context = ExecutionContext(
            question=question,
        )

        intent = classify_intent(
            question,
            request.agent,
        )

        plan = build_plan(
            question,
            intent,
            context.max_tool_calls,
        )

        for step in plan.steps:
            if context.remaining_tool_calls <= 0:
                break

            if context.budget.remaining_seconds <= 0:
                break

            if step.agent == AgentName.REPORT and not any(
                result.status == "completed" for result in context.results
            ):
                context.add_result(
                    AgentResult(
                        agent=AgentName.REPORT,
                        answer=("No completed findings are available for reporting."),
                        status="insufficient_evidence",
                    )
                )

                continue

            agent = self.agent_factory(
                step.agent,
                gateway=self.gateway,
                registry=self.registry,
            )

            try:
                result = agent.run(
                    context,
                    tool_limit=min(
                        step.tool_limit,
                        context.remaining_tool_calls,
                    ),
                )

            except (
                BudgetExceededError,
                ToolBudgetExceededError,
            ) as exc:
                context.add_result(
                    AgentResult(
                        agent=step.agent,
                        answer="Workflow budget exhausted.",
                        status="failed",
                        data={
                            "error": type(exc).__name__,
                        },
                    )
                )

                break

            context.add_result(result)

        status = self.determine_status(
            context.results,
            len(plan.steps),
        )

        return WorkflowResponse(
            execution_id=context.execution_id,
            question=question,
            intent=intent.value,
            agents=[result.agent for result in context.results],
            status=status,
            answer=self.build_answer(context.results),
            results=context.results,
            traces=context.traces,
            usage=context.snapshot(),
            latency_ms=context.latency_ms,
        )


@lru_cache
def get_orchestrator() -> WorkflowOrchestrator:
    return WorkflowOrchestrator()
