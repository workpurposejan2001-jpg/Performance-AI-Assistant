"""Sentence Transformers embedding integration."""

import logging
from typing import Iterable

from app.config import EMBEDDING_MODEL_NAME


LOGGER = logging.getLogger(__name__)
_MODEL = None


def get_embedding_model(model_name: str = EMBEDDING_MODEL_NAME):
    global _MODEL
    if _MODEL is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError("sentence-transformers is not installed.") from exc
        LOGGER.info("Loading embedding model %s", model_name)
        _MODEL = SentenceTransformer(model_name)
    return _MODEL


def embed_texts(texts: Iterable[str], model_name: str = EMBEDDING_MODEL_NAME) -> list[list[float]]:
    values = [text for text in texts]
    if not values:
        return []
    if any(not isinstance(text, str) or not text.strip() for text in values):
        raise ValueError("Texts to embed cannot be empty.")
    try:
        vectors = get_embedding_model(model_name).encode(values, convert_to_numpy=True)
        return [vector.astype(float).tolist() for vector in vectors]
    except Exception as exc:
        raise RuntimeError("Could not generate embeddings.") from exc


def embed_query(query: str, model_name: str = EMBEDDING_MODEL_NAME) -> list[float]:
    if not query.strip():
        raise ValueError("Query cannot be empty.")
    return embed_texts([query], model_name)[0]

