from pathlib import Path

from pypdf import PdfReader


class DocumentLoader:
    def load_pages(self, file_path: str) -> list[dict]:
        path = Path(file_path)
        if path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported.")
        if not path.exists():
            raise FileNotFoundError("Uploaded PDF was not found.")
        reader = PdfReader(str(path))
        pages = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append({"page_number": index, "text": text})
        if not pages:
            raise ValueError(
                "This PDF contains no extractable text. It may be scanned or image-only."
            )
        return pages
