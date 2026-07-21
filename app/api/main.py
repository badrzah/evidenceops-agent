"""
EvidenceOps Agent - FastAPI Service

REST API for the governed research agent.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException

from app.models import HealthResponse, ResearchRequest
from app.orchestrator import run_research

logger = logging.getLogger(__name__)

app = FastAPI(
    title="EvidenceOps Agent API",
    description=(
        "A governed research assistant that retrieves evidence "
        "from the NCA ECC knowledge base and produces "
        "auditable, approval-gated reports."
    ),
    version="1.0.0",
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse()


@app.post("/research")
async def research(request: ResearchRequest) -> dict:
    """
    Run a research query against the governed agent.

    When require_approval is True (default), the agent produces
    a draft but cannot save a report. Set require_approval to
    False to allow saving the final report.
    """
    try:
        logger.info(
            "API research request: require_approval=%s, question=%.80s",
            request.require_approval,
            request.question,
        )
        result = await run_research(
            request.question,
            approved_to_save=not request.require_approval,
        )
        return {"result": result}
    except Exception as exc:
        logger.exception("API request failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
