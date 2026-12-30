import re
from enum import StrEnum

from backend.agents.schemas import AgentName


class Intent(StrEnum):
    RESEARCH = "research"
    ANALYTICS = "analytics"
    COMPLIANCE = "compliance"
    REPORT = "report"
    MULTI_AGENT = "multi_agent"


RESEARCH_TERMS = {
    "policy",
    "policies",
    "document",
    "documents",
    "summarize",
    "explain",
    "requirements",
    "guidelines",
    "according to",
}

ANALYTICS_TERMS = {
    "revenue",
    "expenses",
    "profit",
    "customers",
    "transactions",
    "count",
    "how many",
    "average",
    "total",
    "monthly",
    "quarterly",
    "trend",
    "database",
    "statistics",
    "financial",
}

COMPLIANCE_TERMS = {
    "compliance",
    "violation",
    "violations",
    "audit",
    "missing receipts",
    "unapproved",
    "non-compliant",
    "breach",
    "violating",
}

REPORT_TERMS = {
    "generate report",
    "generate a report",
    "create report",
    "create a report",
    "prepare report",
    "prepare a report",
    "executive report",
    "intelligence report",
    "executive summary",
}


def matches(text: str, terms: set[str]) -> bool:
    return any(
        re.search(
            rf"\b{re.escape(term)}\b",
            text,
        )
        for term in terms
    )


def classify_intent(
    question: str,
    agent: AgentName | None = None,
) -> Intent:
    if agent is not None:
        return {
            AgentName.RESEARCH: Intent.RESEARCH,
            AgentName.DATA_ANALYST: Intent.ANALYTICS,
            AgentName.COMPLIANCE: Intent.COMPLIANCE,
            AgentName.REPORT: Intent.REPORT,
        }[agent]

    text = question.lower().strip()

    if not text:
        raise ValueError("Question cannot be empty")

    if matches(text, REPORT_TERMS):
        return Intent.REPORT

    if matches(text, COMPLIANCE_TERMS):
        return Intent.COMPLIANCE

    research = matches(text, RESEARCH_TERMS)
    analytics = matches(text, ANALYTICS_TERMS)

    if research and analytics:
        if matches(
            text,
            {
                "compare",
                "combine",
                "database",
                "actual records",
            },
        ):
            return Intent.MULTI_AGENT

        return Intent.RESEARCH

    if research:
        return Intent.RESEARCH

    if analytics:
        return Intent.ANALYTICS

    return Intent.RESEARCH
