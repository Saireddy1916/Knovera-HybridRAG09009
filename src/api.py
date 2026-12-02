import logging

from fastapi import Depends, FastAPI, HTTPException

from src.rag_pipeline import ask_question
from src.schemas import QuestionRequest, QuestionResponse
from src.security import verify_api_key


logger = logging.getLogger(__name__)

app = FastAPI(
    title="KnowledgeMind AI",
    description="Enterprise Knowledge Assistant",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "application": "KnowledgeMind AI",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post(
    "/api/v1/ask",
    response_model=QuestionResponse,
    dependencies=[Depends(verify_api_key)],
)
def ask(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty",
        )

    try:
        return ask_question(question)

    except Exception as error:

        logger.error(
            "RAG request failed: %s",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process your question",
        ) from None