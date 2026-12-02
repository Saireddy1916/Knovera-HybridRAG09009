from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class SourceResponse(BaseModel):
    reference_id: str
    source: str
    page: int | str | None = None
    chunk_id: str | None = None
    retrieval_score: float


class QuestionResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceResponse]
    response_time_seconds: float
