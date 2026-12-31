from config import settings


class Chunker:
    def __init__(self, chunk_size: int | None = None, overlap: int | None = None):
        self.chunk_size = chunk_size or settings.rag_chunk_size
        self.overlap = overlap or settings.rag_chunk_overlap
        if self.overlap >= self.chunk_size:
            raise ValueError("Chunk overlap must be smaller than chunk size.")

    def chunk_pages(self, pages: list[dict]) -> list[dict]:
        chunks = []
        for page in pages:
            text = " ".join(page["text"].split())
            start = 0
            while start < len(text):
                end = min(start + self.chunk_size, len(text))
                chunk = text[start:end].strip()
                if chunk:
                    chunks.append(
                        {
                            "page_number": page["page_number"],
                            "text": chunk,
                        }
                    )
                start += self.chunk_size - self.overlap
        return chunks
