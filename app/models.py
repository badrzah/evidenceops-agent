"""
EvidenceOps Agent - Pydantic Models

Request and response models for the FastAPI service.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Request model for the /research endpoint."""
    question: str = Field(
        ...,
        min_length=10,
        description="The research question or objective.",
        examples=[
            "Compare ECC governance controls for high-impact "
            "vs low-risk AI agents.",
        ],
    )
    require_approval: bool = Field(
        default=True,
        description=(
            "If True, the agent cannot save a report without "
            "explicit human approval. If False, auto-approve."
        ),
    )


class HealthResponse(BaseModel):
    """Response model for the /health endpoint."""
    status: str = Field(default="ok")


__all__ = ["ResearchRequest", "HealthResponse"]
