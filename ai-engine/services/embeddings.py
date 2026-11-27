"""Wrapper sobre OllamaEmbeddings de LangChain."""
from __future__ import annotations

import logging
from functools import lru_cache

from langchain_ollama import OllamaEmbeddings

from config import get_settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _get_model() -> OllamaEmbeddings:
    cfg = get_settings()
    return OllamaEmbeddings(
        model=cfg.embed_model,
        base_url=cfg.ollama_base_url,
    )


def embed_query(text: str) -> list[float]:
    return _get_model().embed_query(text)


def embed_documents(texts: list[str]) -> list[list[float]]:
    return _get_model().embed_documents(texts)
