from __future__ import annotations

import logging

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import settings

logger = logging.getLogger(__name__)

BUYERS_COLLECTION = "buyers"
SUPPLIERS_COLLECTION = "suppliers"

_OPPOSITE = {
    "buyer": SUPPLIERS_COLLECTION,
    "supplier": BUYERS_COLLECTION,
}


class VectorStore:
    """Thin wrapper around ChromaDB for buyer/supplier semantic matching."""

    def __init__(self) -> None:
        self._model = SentenceTransformer(settings.embedding_model)
        self._client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self._collections = {
            BUYERS_COLLECTION: self._client.get_or_create_collection(
                BUYERS_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            ),
            SUPPLIERS_COLLECTION: self._client.get_or_create_collection(
                SUPPLIERS_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            ),
        }
        logger.info("VectorStore initialised (model=%s)", settings.embedding_model)

    def _collection_for(self, user_type: str) -> chromadb.Collection:
        name = BUYERS_COLLECTION if user_type == "buyer" else SUPPLIERS_COLLECTION
        return self._collections[name]

    def _embed(self, text: str) -> list[float]:
        return self._model.encode(text).tolist()

    @staticmethod
    def build_document(company_name: str, description: str | None) -> str:
        parts = [company_name]
        if description:
            parts.append(description)
        return " — ".join(parts)

    def add_user(
        self,
        user_id: str,
        user_type: str,
        company_name: str,
        description: str | None = None,
    ) -> None:
        doc = self.build_document(company_name, description)
        collection = self._collection_for(user_type)
        collection.upsert(
            ids=[user_id],
            documents=[doc],
            embeddings=[self._embed(doc)],
            metadatas=[{"user_type": user_type}],
        )
        logger.info("Upserted %s %s into %s", user_type, user_id, collection.name)

    def remove_user(self, user_id: str, user_type: str) -> None:
        collection = self._collection_for(user_type)
        try:
            collection.delete(ids=[user_id])
        except Exception:
            logger.warning("Failed to delete %s from %s", user_id, collection.name)

    def find_matches(
        self,
        user_id: str,
        user_type: str,
        company_name: str,
        description: str | None = None,
        limit: int = 5,
    ) -> list[dict]:
        """Find the best counter-party matches for a given user.

        A buyer is matched against the suppliers collection and vice-versa.
        Returns a list of dicts: [{"user_id": ..., "score": ..., "document": ...}]
        """
        target_collection_name = _OPPOSITE.get(user_type)
        if not target_collection_name:
            return []

        target = self._collections[target_collection_name]
        if target.count() == 0:
            return []

        doc = self.build_document(company_name, description)
        results = target.query(
            query_embeddings=[self._embed(doc)],
            n_results=min(limit, target.count()),
        )

        matches: list[dict] = []
        for idx, uid in enumerate(results["ids"][0]):
            distance = results["distances"][0][idx] if results["distances"] else 0.0
            score = 1.0 - distance  # cosine distance -> similarity
            matches.append(
                {
                    "user_id": uid,
                    "score": round(max(score, 0.0), 4),
                    "document": (results["documents"][0][idx] if results["documents"] else ""),
                }
            )
        return matches


# Module-level singleton, initialised lazily in app lifespan.
_store: VectorStore | None = None


def init_vector_store() -> VectorStore:
    global _store
    _store = VectorStore()
    return _store


def get_vector_store() -> VectorStore:
    if _store is None:
        raise RuntimeError("VectorStore not initialised — call init_vector_store() first")
    return _store
