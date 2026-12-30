from fastapi import APIRouter, HTTPException

from backend.agents.orchestrator import get_orchestrator
from backend.agents.schemas import (
    AgentName,
    WorkflowRequest,
    WorkflowResponse,
)
from backend.services.conversations import get_conversation
from backend.services.executions import save_execution
from backend.tools.registry import get_tool_registry

router = APIRouter(
    prefix="/api/agents",
    tags=["Agents"],
)

AGENT_DETAILS = {
    AgentName.RESEARCH: {
        "name": "Research Agent",
        "description": (
            "Searches enterprise documents and produces evidence-backed findings."
        ),
    },
    AgentName.DATA_ANALYST: {
        "name": "Data Analyst Agent",
        "description": (
            "Analyzes business data using read-only SQL and statistical tools."
        ),
    },
    AgentName.COMPLIANCE: {
        "name": "Compliance Agent",
        "description": (
            "Compares documented policies with "
            "business records to identify potential issues."
        ),
    },
    AgentName.REPORT: {
        "name": "Report Agent",
        "description": (
            "Consolidates verified findings into downloadable intelligence reports."
        ),
    },
}


@router.get("")
def list_agents():
    registry = get_tool_registry()

    return [
        {
            "id": agent.value,
            **AGENT_DETAILS[agent],
            "tools": registry.describe(agent),
            "status": "available",
        }
        for agent in AgentName
    ]


@router.post(
    "/run",
    response_model=WorkflowResponse,
)
def run_agent(request: WorkflowRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty",
        )

    if request.conversation_id:
        conversation = get_conversation(request.conversation_id)

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found",
            )

    response = get_orchestrator().run(request)

    save_execution(
        response,
        conversation_id=request.conversation_id,
    )

    return response
