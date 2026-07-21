"""
EvidenceOps Agent - Knowledge Ingestion Pipeline

Loads documents from data/, chunks them with configurable
sentence splitting, creates a VectorStoreIndex, enriches
metadata, and persists the index to storage/.
"""

from __future__ import annotations

import logging
from pathlib import Path

from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter

from app.config import config
from app.services.llm import configure_models

logger = logging.getLogger(__name__)


def build_index() -> None:
    """
    Load, chunk, embed, and persist the document index.

    Steps:
    1. Validate the data directory exists and has files.
    2. Read all documents recursively.
    3. Enrich metadata with source_type and collection tag.
    4. Chunk with SentenceSplitter at the configured size.
    5. Build and persist the VectorStoreIndex.
    """
    configure_models()

    data_path = Path(config.data_dir)
    storage_path = Path(config.storage_dir)

    # ── Validate ──
    if not data_path.exists():
        raise RuntimeError(
            f"Data directory does not exist: {data_path}. "
            "Place domain documents in data/ and run ingestion."
        )

    # ── Load documents ──
    logger.info("Loading documents from %s ...", data_path)
    documents = SimpleDirectoryReader(
        str(data_path), recursive=True
    ).load_data()

    if not documents:
        raise RuntimeError(
            f"No documents found in {data_path}. "
            "Add at least one document before ingesting."
        )

    # ── Enrich metadata ──
    for doc in documents:
        file_name = doc.metadata.get("file_name", "unknown")
        doc.metadata["source_type"] = Path(file_name).suffix.lower()
        doc.metadata["collection"] = "evidenceops_knowledge"

    logger.info(
        "Loaded %d document(s); file types: %s",
        len(documents),
        {doc.metadata["source_type"] for doc in documents},
    )

    # ── Chunk ──
    splitter = SentenceSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
    )
    nodes = splitter.get_nodes_from_documents(documents)
    logger.info(
        "Chunked into %d nodes (chunk_size=%d, overlap=%d)",
        len(nodes),
        config.chunk_size,
        config.chunk_overlap,
    )

    # ── Build and persist index ──
    storage_path.mkdir(parents=True, exist_ok=True)
    index = VectorStoreIndex(nodes, show_progress=True)
    index.storage_context.persist(persist_dir=str(storage_path))

    logger.info(
        "Index persisted to %s (%d docs, %d nodes).",
        storage_path,
        len(documents),
        len(nodes),
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    build_index()
