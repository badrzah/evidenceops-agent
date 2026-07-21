"""
EvidenceOps Agent - Central Configuration

Loads environment variables and provides typed settings
for the LLM, embedding model, and project paths.
"""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


class Config:
    """Typed configuration loaded from environment variables."""

    # ── LLM (Groq via OpenAI-compatible API) ──
    llm_model: str = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_base_url: str = "https://api.groq.com/openai/v1"

    # ── HuggingFace ──
    hf_token: str = os.getenv("HF_TOKEN", "")

    # ── Embedding (HuggingFace local) ──
    embedding_model: str = os.getenv(
        "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )

    # ── Paths ──
    base_dir: Path = Path(__file__).resolve().parent.parent
    data_dir: str = str(base_dir / "data")
    storage_dir: str = str(base_dir / "storage")
    reports_dir: str = str(base_dir / "reports")

    # ── Retrieval ──
    top_k: int = int(os.getenv("TOP_K", "5"))
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "700"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "100"))

    # ── Agent bounds ──
    max_tool_calls: int = int(os.getenv("MAX_TOOL_CALLS", "20"))

    # ── Validation ──
    def validate(self) -> None:
        """Raise a clear error if critical config is missing."""
        missing = []
        if not self.groq_api_key:
            missing.append("GROQ_API_KEY")
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}. "
                f"Check your .env file at {env_path}."
            )


config = Config()

__all__ = ["config", "Config"]
