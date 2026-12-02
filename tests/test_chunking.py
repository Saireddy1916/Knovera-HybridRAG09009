from langchain_core.documents import Document
from src.chunking import chunk_documents


def test_chunk_creation():

    documents = [
        Document(
            page_content="Company policy information. " * 100,
            metadata={"source": "test.txt"},
        )
    ]

    chunks = chunk_documents(documents)

    assert len(chunks) > 1


def test_chunk_size():

    documents = [
        Document(
            page_content="Company information. " * 100, metadata={"source": "test.txt"}
        )
    ]

    chunks = chunk_documents(documents)

    for chunk in chunks:
        assert len(chunk.page_content) <= 500


def test_chunk_metadata():

    documents = [
        Document(
            page_content="Employees receive annual leave.",
            metadata={"source": "test.txt"},
        )
    ]

    chunks = chunk_documents(documents)

    assert chunks[0].metadata["source"] == "test.txt"
    assert "chunk_id" in chunks[0].metadata
