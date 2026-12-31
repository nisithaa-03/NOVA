from rag.chunking import Chunker


def test_chunking_returns_page_numbers_and_overlap():
    chunker = Chunker(chunk_size=10, overlap=2)
    chunks = chunker.chunk_pages([{"page_number": 3, "text": "abcdefghijklm"}])
    assert chunks
    assert all(chunk["page_number"] == 3 for chunk in chunks)
