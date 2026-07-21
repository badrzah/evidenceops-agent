"""
EvidenceOps Agent - Orchestration and Approval Layer

Coordinates research runs, bounded execution, and the
approval gate. The approval gate is enforced by tool
availability — unapproved runs cannot call save_report.
"""

from __future__ import annotations

import logging
from enum import Enum

from app.agents.research_agent import build_agent
from app.config import config

logger = logging.getLogger(__name__)


class ResearchStatus(str, Enum):
    """Tracks the status of a research request through its lifecycle."""
    DRAFT = "draft"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    FAILED = "failed"


MAX_TOOL_CALLS = config.max_tool_calls


async def run_research(
    question: str,
    approved_to_save: bool = False,
) -> str:
    """
    Execute a research objective with the governed agent.

    The agent uses the available tools to retrieve evidence,
    synthesise findings, and (if approved) save a report.

    Args:
        question: The research question or objective.
        approved_to_save: If True, the save_report tool is available
                          and the agent may save the final report.
                          If False, the agent can only produce a draft.

    Returns:
        The agent's response as a string.
    """
    # ── Validate input ──
    question = question.strip()
    if not question:
        return "ERROR: Research question cannot be empty."
    if len(question) < 10:
        return (
            "ERROR: Please provide a more specific research "
            "question (at least 10 characters)."
        )

    # ── Build agent with appropriate tool set ──
    agent = build_agent(approved_to_save=approved_to_save)

    # ── Determine execution constraint ──
    approval_instruction = (
        "The user has approved saving the final report. "
        "You may use save_report after a final check."
        if approved_to_save
        else (
            "Do not call save_report. Return a draft and "
            "request approval before saving."
        )
    )

    prompt = (
        f"Research objective: {question}\n\n"
        f"Execution constraint: {approval_instruction}\n\n"
        f"Use the available tools and produce an "
        f"evidence-grounded response."
    )

    try:
        logger.info(
            "Running research (approved_to_save=%s): %.80s",
            approved_to_save,
            question,
        )
        result = await agent.run(user_msg=prompt)
        return str(result)
    except Exception as exc:
        logger.exception("Research run failed: %s", exc)
        return (
            f"ERROR: Research run failed — {exc}\n\n"
            f"Status: {ResearchStatus.FAILED.value}"
        )


__all__ = ["run_research", "ResearchStatus"]
