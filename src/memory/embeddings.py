"""Embedding backends: sentence-transformers (local) with fallback."""
import os
from typing import List

from ..logger import get_logger

log = get_logger(__name__)


class BaseEmbedder:
    dim: int = 0

    def encode(self, texts: List[str]) -> List[List[float]]:
        raise NotImplementedError


class SentenceTransformerEmbedder(BaseEmbedder):
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self._model = SentenceTransformer(model_name)
        self.dim = self._model.get_sentence_embedding_dimension()
        log.info("Loaded sentence-transformers model '%s' (dim=%d).", model_name, self.dim)

    def encode(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        vecs = self._model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        return [v.tolist() for v in vecs]


class HashEmbedder(BaseEmbedder):
    """Fallback: deterministic hash embedding (no ML deps)."""
    def __init__(self, dim: int = 384):
        self.dim = dim

    def encode(self, texts: List[str]) -> List[List[float]]:
        out: List[List[float]] = []
        for t in texts:
            vec = [0.0] * self.dim
            for tok in t.lower().split():
                idx = hash(tok) % self.dim
                vec[idx] += 1.0
            norm = sum(v * v for v in vec) ** 0.5 or 1.0
            out.append([v / norm for v in vec])
        return out


def get_embedder():
    provider = os.environ.get("EMBEDDING_PROVIDER", "sentence_transformers").lower()
    model = os.environ.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    if provider == "hash":
        return HashEmbedder()
    try:
        return SentenceTransformerEmbedder(model)
    except Exception as exc:
        log.warning("sentence-transformers failed (%s) — using HashEmbedder.", exc)
        return HashEmbedder()
