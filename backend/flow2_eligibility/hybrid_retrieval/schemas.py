from datetime import date
from pydantic import BaseModel, Field


class HybridSearchQuery(BaseModel):
    query_text: str = Field(min_length=1)
    query_embedding: list[float] | None = None
    scheme_code: str | None = None
    top_k: int = Field(default=6, ge=1, le=25)
    rrf_k: int = Field(default=60, ge=1, le=200)


class RetrievedClause(BaseModel):
    chunk_id: int
    circular_id: int
    circular_no: str
    circular_title: str
    scheme_code: str | None = None
    effective_date: date | None = None
    clause_ref: str | None = None
    content: str
    dense_rank: int | None = None
    lexical_rank: int | None = None
    rrf_score: float