import logging
from functools import lru_cache

from backend.app.core.config import settings
from backend.app.services.cache import retrieval_cache

logger = logging.getLogger(__name__)
COLLECTION_NAME = "medical_knowledge"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # 384-dim, same as the seeded vectors


@lru_cache
def _embedder():
    from fastembed import TextEmbedding
    return TextEmbedding(EMBED_MODEL)


@lru_cache
def _qdrant():
    from qdrant_client import QdrantClient
    return QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key, timeout=15)


def embed(text: str) -> list[float]:
    return next(iter(_embedder().embed([text]))).tolist()


def retrieve_context(query: str, limit: int = 3) -> list[str]:
    """Knowledge-base passages for a test name. Returns [] if retrieval is unavailable."""
    key = query.lower()
    if key in retrieval_cache:
        return retrieval_cache[key]
    try:
        points = _qdrant().query_points(
            collection_name=COLLECTION_NAME, query=embed(query), limit=limit
        ).points
        contexts = [p.payload["text"] for p in points]
    except Exception as exc:
        logger.warning("Retrieval failed: %s", type(exc).__name__)
        return []
    retrieval_cache[key] = contexts
    return contexts
