"""
EvidenceOps Agent - Index Service

Handles loading a persisted VectorStoreIndex from storage
and creating a query engine for the agent tools.
"""

from __future__ import annotations

import logging

from llama_index.core import StorageContext, load_index_from_storage
from llama_index.core.base.base_query_engine import BaseQueryEngine

from app.config import config
from app.services.llm import configure_models

logger = logging.getLogger(__name__)

# Cache the query engine so we only load once per process
_query_engine: BaseQueryEngine | None = None


def load_query_engine() -> BaseQueryEngine:
    """
    Load the persisted vector index and return a query engine.

    The index is cached after the first load to avoid repeated
    deserialisation overhead.
    """
    global _query_engine

    if _query_engine is not None:
        return _query_engine

    configure_models()

    logger.info("Loading persisted index from %s", config.storage_dir)
    storage_context = StorageContext.from_defaults(
        persist_dir=config.storage_dir
    )
    index = load_index_from_storage(storage_context)

    _query_engine = index.as_query_engine(
        similarity_top_k=config.top_k,
    )
    logger.info(
        "Query engine ready (top_k=%d)", config.top_k
    )
    return _query_engine


def clear_query_engine_cache() -> None:
    """Force reload on next call. Useful after re-ingestion."""
    global _query_engine
    _query_engine = None


__all__ = ["load_query_engine", "clear_query_engine_cache"]
