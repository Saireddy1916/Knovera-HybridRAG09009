from fastapi.testclient import TestClient

from src.api import app


client = TestClient(app)


def test_home_endpoint():

    response = client.get("/")

    assert response.status_code == 200


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


def test_empty_question():

    response = client.post("/api/v1/ask", json={"question": ""})

    assert response.status_code in [400, 422]


def test_whitespace_question():

    response = client.post("/api/v1/ask", json={"question": "   "})

    assert response.status_code == 400


def test_missing_question():

    response = client.post("/api/v1/ask", json={})

    assert response.status_code == 422


def test_long_question():

    response = client.post("/api/v1/ask", json={"question": "a" * 2001})

    assert response.status_code == 422


def test_successful_question(monkeypatch):

    def mock_answer(question):

        return {
            "question": question,
            "answer": "Employees receive 24 leave days. [S1]",
            "sources": [
                {
                    "reference_id": "S1",
                    "source": "company_policy.pdf",
                    "page": 1,
                    "chunk_id": "test_chunk",
                    "retrieval_score": 0.016,
                }
            ],
            "response_time_seconds": 0.1,
        }

    monkeypatch.setattr("src.api.ask_question", mock_answer)

    response = client.post(
        "/api/v1/ask", json={"question": "What is the annual leave policy?"}
    )

    assert response.status_code == 200
    assert "24" in response.json()["answer"]
    assert len(response.json()["sources"]) == 1
