import pytest

from langchain_core.documents import Document

from src.rag_pipeline import ask_question


class MockRetriever:
    def retrieve(self, question):

        return [
            {
                "document": Document(
                    page_content=("Employees receive 24 annual leave days."),
                    metadata={
                        "source": "company_policy.pdf",
                        "page": 1,
                        "chunk_id": "test_chunk",
                    },
                ),
                "score": 0.016,
            }
        ]


def test_empty_question():

    with pytest.raises(ValueError):
        ask_question("")


def test_rag_answer(monkeypatch):

    monkeypatch.setattr("src.rag_pipeline.get_retriever", lambda: MockRetriever())

    monkeypatch.setattr(
        "src.rag_pipeline.generate_response",
        lambda system, user: "Employees receive 24 annual leave days. [S1]",
    )

    result = ask_question("How many annual leave days are available?")

    assert "24" in result["answer"]
    assert len(result["sources"]) == 1


def test_invalid_citation(monkeypatch):

    monkeypatch.setattr("src.rag_pipeline.get_retriever", lambda: MockRetriever())

    monkeypatch.setattr(
        "src.rag_pipeline.generate_response",
        lambda system, user: "Employees receive 100 annual leave days. [S99]",
    )

    result = ask_question("What is the leave policy?")

    assert result["sources"] == []
    assert "sufficient information" in result["answer"]


def test_missing_citation(monkeypatch):

    monkeypatch.setattr("src.rag_pipeline.get_retriever", lambda: MockRetriever())

    monkeypatch.setattr(
        "src.rag_pipeline.generate_response",
        lambda system, user: "Employees receive 100 days.",
    )

    result = ask_question("What is the leave policy?")

    assert result["sources"] == []
    assert "sufficient information" in result["answer"]
