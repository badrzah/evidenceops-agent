"""
EvidenceOps Agent - LLM and Embedding Model Configuration

Centralises model setup via LlamaIndex's Settings singleton
so all modules use consistent models.

Groq provides an OpenAI-compatible API but uses non-OpenAI model
names and only supports chat completions (not text completions).
This module patches the relevant registries and routes the
`complete()` calls through chat completions.
"""

from __future__ import annotations

import logging
from typing import Any

from llama_index.core import Settings
from llama_index.core.base.llms.types import (
    ChatMessage,
    ChatResponse,
    CompletionResponse,
    MessageRole,
)
from llama_index.llms.openai import OpenAI as OpenAILLM
from app.services.embeddings import DirectHuggingFaceEmbedding

from app.config import config

logger = logging.getLogger(__name__)

# ── Groq model context windows ──
GROQ_MODEL_CONTEXT_WINDOWS: dict[str, int] = {
    "llama-3.3-70b-versatile": 131072,
    "llama-3.1-8b-instant": 131072,
    "llama-3.2-3b-preview": 8192,
    "llama-3.2-1b-preview": 8192,
    "llama-3.2-90b-vision-preview": 131072,
    "llama-3.2-11b-vision-preview": 131072,
    "mixtral-8x7b-32768": 32768,
    "gemma2-9b-it": 8192,
    "llama-guard-3-8b": 8192,
}

_GROQ_PATCHED = False


def _patch_registries() -> None:
    """
    Patch both the LlamaIndex OpenAI model registry and the
    tiktoken encoding registry so Groq model names are recognised.
    """
    global _GROQ_PATCHED
    if _GROQ_PATCHED:
        return

    # ── Patch LlamaIndex OpenAI model registry ──
    try:
        import llama_index.llms.openai.utils as openai_utils
        for model_name, ctx_size in GROQ_MODEL_CONTEXT_WINDOWS.items():
            if model_name not in openai_utils.ALL_AVAILABLE_MODELS:
                openai_utils.ALL_AVAILABLE_MODELS[model_name] = ctx_size
            if model_name not in openai_utils.CHAT_MODELS:
                openai_utils.CHAT_MODELS[model_name] = ctx_size
    except (ImportError, AttributeError) as exc:
        logger.warning("Could not patch OpenAI model registry: %s", exc)

    # ── Patch tiktoken encoding registry ──
    try:
        import tiktoken.model as tiktoken_model
        for model_name in GROQ_MODEL_CONTEXT_WINDOWS:
            if model_name not in tiktoken_model.MODEL_TO_ENCODING:
                tiktoken_model.MODEL_TO_ENCODING[model_name] = "cl100k_base"
    except (ImportError, AttributeError) as exc:
        logger.warning("Could not patch tiktoken registry: %s", exc)

    _GROQ_PATCHED = True
    logger.debug(
        "Patched %d Groq models into registries.",
        len(GROQ_MODEL_CONTEXT_WINDOWS),
    )


class GroqLLM(OpenAILLM):
    """
    OpenAI-compatible LLM wrapper for Groq.

    Routes all text-completion calls through chat completions,
    since Groq only exposes a chat completions API.
    """

    def __init__(self, **kwargs: Any) -> None:
        kwargs.setdefault("is_chat_model", True)
        super().__init__(**kwargs)

    @property
    def metadata(self) -> Any:
        _patch_registries()
        return super().metadata

    def _complete(self, prompt: str, **kwargs: Any) -> CompletionResponse:
        """
        Route text completions through chat completions.

        Groq's API only exposes chat completions, but LlamaIndex's
        response synthesizer calls `complete()`. This override
        wraps the prompt in a user message and calls `_chat()`.
        """
        messages = [
            ChatMessage(
                role=MessageRole.USER,
                content=prompt,
            )
        ]
        chat_response: ChatResponse = self._chat(messages, **kwargs)
        return CompletionResponse(
            text=chat_response.message.content or "",
            raw=chat_response.raw,
            additional_kwargs=chat_response.additional_kwargs,
        )


def configure_models() -> None:
    """
    Configure the shared LLM (Groq) and embedding model (HuggingFace)
    used by all LlamaIndex components.
    """
    config.validate()
    _patch_registries()

    # ── LLM: Groq via OpenAI-compatible API ──
    llm = GroqLLM(
        model=config.llm_model,
        api_key=config.groq_api_key,
        api_base=config.groq_base_url,
        temperature=config.llm_temperature,
        max_retries=3,
    )
    Settings.llm = llm
    logger.info(
        "LLM configured: model=%s via %s (temperature=%.1f)",
        config.llm_model,
        config.groq_base_url,
        config.llm_temperature,
    )

    # ── Embeddings: local HuggingFace model (direct, no sentence-transformers) ──
    embed_model = DirectHuggingFaceEmbedding(
        model_name=config.embedding_model,
        embed_batch_size=32,
    )
    Settings.embed_model = embed_model
    logger.info(
        "Embedding model configured: %s",
        config.embedding_model,
    )


__all__ = ["configure_models", "GroqLLM"]
