from google import genai
from google.genai import types

from config import settings


class EmbeddingClient:
    def __init__(self, api_key: str | None = None):
        key = api_key or settings.gemini_api_key
        if not key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        self.client = genai.Client(api_key=key)

    def embed(self, text: str, task_type: str = "RETRIEVAL_DOCUMENT") -> list[float]:
        response = self.client.models.embed_content(
            model=settings.embedding_model,
            contents=text,
            config=types.EmbedContentConfig(task_type=task_type),
        )
        if not response.embeddings:
            raise RuntimeError("Gemini returned no embedding.")
        return list(response.embeddings[0].values)
