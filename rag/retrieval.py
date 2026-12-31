import json

import numpy as np

from config import settings
from database.db_manager import DatabaseManager
from rag.embeddings import EmbeddingClient


class RetrievalIndex:
    def __init__(self, db: DatabaseManager, embeddings: EmbeddingClient):
        self.db = db
        self.embeddings = embeddings

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict]:
        top_k = top_k or settings.rag_top_k
        query_embedding = np.asarray(
            self.embeddings.embed(query, task_type="RETRIEVAL_QUERY"),
            dtype=np.float32,
        )
        rows = self.db.query(
            """
            SELECT c.*, d.name AS document_name
            FROM document_chunks c
            JOIN documents d ON d.id = c.document_id
            WHERE c.embedding IS NOT NULL
            """
        )
        scored = []
        for row in rows:
            try:
                chunk_embedding = np.asarray(json.loads(row["embedding"]), dtype=np.float32)
            except (json.JSONDecodeError, TypeError):
                continue
            denominator = np.linalg.norm(query_embedding) * np.linalg.norm(chunk_embedding)
            similarity = (
                float(np.dot(query_embedding, chunk_embedding) / denominator) if denominator else 0
            )
            scored.append(
                {
                    "document_name": row["document_name"],
                    "page_number": row["page_number"],
                    "content": row["content"],
                    "score": similarity,
                }
            )
        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:top_k]
