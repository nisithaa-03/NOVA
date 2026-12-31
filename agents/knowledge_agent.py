import json
import shutil
import time
from pathlib import Path

from google import genai

from config import settings
from database.db_manager import DatabaseManager
from rag.chunking import Chunker
from rag.document_loader import DocumentLoader
from rag.embeddings import EmbeddingClient
from rag.retrieval import RetrievalIndex


class KnowledgeAgent:
    name = "Knowledge Agent"

    def __init__(self, db: DatabaseManager):
        self.db = db
        self.loader = DocumentLoader()
        self.chunker = Chunker()
        self.embeddings = EmbeddingClient() if settings.gemini_api_key else None
        self.retrieval = RetrievalIndex(db, self.embeddings) if self.embeddings else None
        self.client = (
            genai.Client(api_key=settings.gemini_api_key) if settings.gemini_api_key else None
        )

    def upload(self, uploaded_file) -> dict:
        if Path(uploaded_file.name).suffix.lower() != ".pdf":
            raise ValueError("Unsupported file type. Please upload a PDF.")
        if uploaded_file.size > settings.max_upload_mb * 1024 * 1024:
            raise ValueError(f"The PDF exceeds the {settings.max_upload_mb} MB limit.")
        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)
        safe_name = Path(uploaded_file.name).name
        destination = upload_dir / safe_name
        with destination.open("wb") as file:
            shutil.copyfileobj(uploaded_file, file)
        document_id = self.db.execute(
            """
            INSERT INTO documents (name, file_path, file_type, status)
            VALUES (?, ?, ?, 'processing')
            """,
            (safe_name, str(destination), "pdf"),
        )
        try:
            pages = self.loader.load_pages(str(destination))
            chunks = self.chunker.chunk_pages(pages)
            if not self.embeddings:
                raise RuntimeError(
                    "GEMINI_API_KEY is not configured; embeddings cannot be generated."
                )
            for index, chunk in enumerate(chunks):
                embedding = self.embeddings.embed(chunk["text"])
                self.db.execute(
                    """
                    INSERT INTO document_chunks
                    (document_id, chunk_index, page_number, content, embedding)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        document_id,
                        index,
                        chunk["page_number"],
                        chunk["text"],
                        json.dumps(embedding),
                    ),
                )
            self.db.execute(
                "UPDATE documents SET page_count=?, status='ready' WHERE id=?",
                (len(pages), document_id),
            )
            return {
                "id": document_id,
                "name": safe_name,
                "page_count": len(pages),
                "chunk_count": len(chunks),
                "status": "ready",
            }
        except Exception as exc:
            self.db.execute(
                "UPDATE documents SET status=? WHERE id=?",
                (f"error: {str(exc)[:180]}", document_id),
            )
            raise

    def answer(self, question: str) -> dict:
        start = time.time()
        if not self.retrieval:
            return {
                "success": False,
                "message": (
                    "Document search is unavailable because GEMINI_API_KEY is not configured."
                ),
                "sources": [],
                "duration_ms": 0,
            }
        try:
            chunks = self.retrieval.retrieve(question)
            if not chunks:
                return {
                    "success": True,
                    "message": (
                        "The uploaded documents do not contain enough information "
                        "to answer this question."
                    ),
                    "sources": [],
                    "duration_ms": int((time.time() - start) * 1000),
                }
            context = "\n\n".join(
                f"[Document: {c['document_name']}, Page: {c['page_number']}]\n{c['content']}"
                for c in chunks
            )
            if not self.client:
                return {
                    "success": False,
                    "message": "Gemini is unavailable.",
                    "sources": chunks,
                    "duration_ms": int((time.time() - start) * 1000),
                }
            prompt = (
                "Answer only from the supplied document context. "
                "Include document names and page numbers. "
                "If the context does not contain the answer, "
                "say that explicitly. Do not make unsupported assumptions.\n\n"
                f"Question: {question}\n\nContext:\n{context}"
            )
            response = self.client.models.generate_content(
                model=settings.gemini_model, contents=prompt
            )
            return {
                "success": True,
                "message": response.text or "No answer was generated.",
                "sources": chunks,
                "duration_ms": int((time.time() - start) * 1000),
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Document question answering failed: {exc}",
                "sources": [],
                "duration_ms": int((time.time() - start) * 1000),
            }

    def remove(self, document_id: int) -> None:
        rows = self.db.query("SELECT file_path FROM documents WHERE id=?", (document_id,))
        if rows:
            path = Path(rows[0]["file_path"])
            if path.exists():
                path.unlink()
        self.db.execute("DELETE FROM documents WHERE id=?", (document_id,))

    def list_documents(self) -> list:
        return self.db.query("SELECT * FROM documents ORDER BY created_at DESC")
