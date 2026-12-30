from backend.agents.context import ExecutionContext
from backend.agents.schemas import (
    AgentName,
    AgentResult,
    ToolCall,
    ToolName,
)
from backend.tools.registry import get_tool_registry


class ReportAgent:
    name = AgentName.REPORT

    def __init__(self, registry=None):
        self.registry = registry if registry is not None else get_tool_registry()

    def run(
        self,
        context: ExecutionContext,
        tool_limit: int | None = None,
    ) -> AgentResult:
        if not context.results:
            return AgentResult(
                agent=self.name,
                answer="No previous agent findings are available.",
                status="insufficient_evidence",
            )

        if context.remaining_tool_calls == 0 or tool_limit == 0:
            return AgentResult(
                agent=self.name,
                answer="Report tool budget exhausted.",
                status="partial",
            )

        sections = [
            "## Executive Summary",
            "",
            f"Request: {context.question}",
            "",
        ]

        citations = []
        seen = set()

        for result in context.results:
            if result.agent == self.name:
                continue

            heading = result.agent.value.replace(
                "_",
                " ",
            ).title()

            sections.extend(
                [
                    f"## {heading}",
                    "",
                    f"Status: {result.status}",
                    "",
                    result.answer,
                    "",
                ]
            )

            for citation in result.citations:
                key = (
                    citation["chunk_id"],
                    citation["quote"],
                )

                if key not in seen:
                    seen.add(key)
                    citations.append(citation)

        sections.extend(
            [
                "## Limitations",
                "",
                "Findings are based on available documents and "
                "synthetic business records.",
                "Potential compliance violations require human review.",
            ]
        )

        content = "\n".join(sections)

        report = self.registry.execute(
            self.name,
            ToolCall(
                tool=ToolName.GENERATE_REPORT,
                arguments={
                    "title": "Mindful Intelligence Report",
                    "content": content[:30000],
                    "citations": citations[:30],
                },
            ),
            context,
        )

        return AgentResult(
            agent=self.name,
            answer=content[:30000],
            citations=citations[:30],
            data={"report": report},
        )
