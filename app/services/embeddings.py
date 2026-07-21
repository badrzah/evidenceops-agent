"""
EvidenceOps Agent - Custom HuggingFace Embeddings

A lightweight embedding model using HuggingFace transformers
directly (without sentence-transformers) to avoid segfaults
on Python 3.14+.
"""

from __future__ import annotations

import logging
from typing import Any, List, Optional

import numpy as np
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.bridge.pydantic import PrivateAttr

logger = logging.getLogger(__name__)


class DirectHuggingFaceEmbedding(BaseEmbedding):
    """
    Embedding model using HuggingFace transformers directly.

    Uses the `transformers` library to load a model and tokenizer,
    then computes mean-pooled embeddings. Avoids sentence-transformers
    which causes segfaults on Python 3.14.
    """

    model_name: str = "BAAI/bge-small-en-v1.5"
    normalize: bool = True
    max_length: int = 512

    _model: Any = PrivateAttr()
    _tokenizer: Any = PrivateAttr()

    def __init__(
        self,
        model_name: str = "BAAI/bge-small-en-v1.5",
        embed_batch_size: int = 32,
        max_length: int = 512,
        normalize: bool = True,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            model_name=model_name,
            embed_batch_size=embed_batch_size,
            max_length=max_length,
            normalize=normalize,
            **kwargs,
        )
        self._load_model()

    def _load_model(self) -> None:
        """Load the tokenizer and model from HuggingFace."""
        from transformers import AutoModel, AutoTokenizer

        logger.info("Loading embedding model: %s ...", self.model_name)
        self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self._model = AutoModel.from_pretrained(self.model_name)
        self._model.eval()
        logger.info("Embedding model loaded: %s", self.model_name)

    def _mean_pooling(
        self, model_output: Any, attention_mask: Any
    ) -> np.ndarray:
        """Mean pooling over token embeddings, masking padding tokens."""
        token_embeddings = model_output[0]
        input_mask_expanded = (
            attention_mask.unsqueeze(-1)
            .expand(token_embeddings.size())
            .float()
        )
        return (
            (token_embeddings * input_mask_expanded).sum(1)
            / input_mask_expanded.sum(1).clamp(min=1e-9)
        ).detach().numpy()

    def _embed(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of texts."""
        import torch

        encoded = self._tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=self.max_length,
            return_tensors="pt",
        )

        with torch.no_grad():
            outputs = self._model(**encoded)

        embeddings = self._mean_pooling(outputs, encoded["attention_mask"])

        if self.normalize:
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            embeddings = embeddings / np.maximum(norms, 1e-12)

        return embeddings.tolist()

    @classmethod
    def class_name(cls) -> str:
        return "DirectHuggingFaceEmbedding"

    async def _aget_query_embedding(self, query: str) -> List[float]:
        return self._get_query_embedding(query)

    async def _aget_text_embedding(self, text: str) -> List[float]:
        return self._get_text_embedding(text)

    def _get_query_embedding(self, query: str) -> List[float]:
        return self._embed([query])[0]

    def _get_text_embedding(self, text: str) -> List[float]:
        return self._embed([text])[0]

    def _get_text_embeddings(
        self, texts: List[str]
    ) -> List[List[float]]:
        return self._embed(texts)


__all__ = ["DirectHuggingFaceEmbedding"]
