"""ChromaDB-backed per-bot vector memory (RAG)."""
import hashlib
import os
from typing import Dict, List

from ..logger import get_logger
from .embeddings import get_embedder

log = get_logger(__name__)

VECTOR_DB_PATH = os.environ.get("VECTOR_DB_PATH", "data/vectors")


class VectorStore:
    """Thin wrapper around chromadb with per-bot collections."""

    def __init__(self, path: str = VECTOR_DB_PATH):
        os.makedirs(path, exist_ok=True)
        import chromadb
        self._client = chromadb.PersistentClient(path=path)
        self._embedder = get_embedder()
        log.info("VectorStore ready at %s (dim=%d).", path, self._embedder.dim)

    def _collection(self, bot_id: str):
        safe = "".join(c if c.isalnum() else "_" for c in bot_id)[:60]
        return self._client.get_or_create_collection(name=f"bot_{safe}")

    @staticmethod
    def _doc_id(text: str) -> str:
        return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]

    def add(self, bot_id: str, texts: List[str], metadatas: List[Dict] | None = None) -> int:
        if not texts:
            return 0
        col = self._collection(bot_id)
        vecs = self._embedder.encode(texts)
        ids = [self._doc_id(f"{bot_id}:{t}") for t in texts]
        metas = metadatas or [{"source": "manual"} for _ in texts]
        try:
            col.upsert(ids=ids, embeddings=vecs, documents=texts, metadatas=metas)
            return len(ids)
        except Exception as exc:
            log.error("VectorStore.add failed: %s", exc)
            return 0

    def add_from_file(self, bot_id: str, path: str, chunk_size: int = 800) -> int:
        """Split file into chunks and index them."""
        if not os.path.exists(path):
            log.warning("File not found: %s", path)
            return 0
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except OSError as exc:
            log.error("Read failed: %s", exc)
            return 0

        chunks = [content[i:i + chunk_size] for i in range(0, len(content), chunk_size)]
        metas = [{"source": os.path.basename(path), "chunk": i} for i in range(len(chunks))]
        return self.add(bot_id, chunks, metas)

    def search(self, bot_id: str, query: str, k: int = 4) -> List[str]:
        try:
            col = self._collection(bot_id)
            if col.count() == 0:
                return []
            qvec = self._embedder.encode([query])[0]
            res = col.query(query_embeddings=[qvec], n_results=min(k, col.count()))
            docs = res.get("documents") or []
            return docs[0] if docs else []
        except Exception as exc:
            log.warning("VectorStore.search failed: %s", exc)
            return []

    def clear(self, bot_id: str) -> bool:
        try:
            self._client.delete_collection(name=f"bot_{''.join(c if c.isalnum() else '_' for c in bot_id)[:60]}")
            return True
        except Exception as exc:
            log.warning("Clear failed: %s", exc)
            return False

    def stats(self, bot_id: str) -> int:
        try:
            return self._collection(bot_id).count()
        except Exception:
            return 0


_store: VectorStore | None = None


def get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store
