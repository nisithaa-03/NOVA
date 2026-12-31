import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    embedding_model: str = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
    search_provider: str = os.getenv("SEARCH_PROVIDER", "duckduckgo")
    search_api_key: str = os.getenv("SEARCH_API_KEY", "")
    search_engine_id: str = os.getenv("SEARCH_ENGINE_ID", "")
    database_path: str = os.getenv("DATABASE_PATH", "nova.db")
    upload_dir: str = os.getenv("UPLOAD_DIR", "uploads")
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "25"))
    rag_chunk_size: int = int(os.getenv("RAG_CHUNK_SIZE", "1200"))
    rag_chunk_overlap: int = int(os.getenv("RAG_CHUNK_OVERLAP", "150"))
    rag_top_k: int = int(os.getenv("RAG_TOP_K", "5"))
    short_term_limit: int = int(os.getenv("SHORT_TERM_LIMIT", "20"))


settings = Settings()
