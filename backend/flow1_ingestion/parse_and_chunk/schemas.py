from pydantic import BaseModel, Field


class CircularChunkDraft(BaseModel):
    chunk_index: int = Field(ge=0)
    clause_ref: str | None = None
    content: str = Field(min_length=1)
    char_start: int = Field(ge=0)
    char_end: int = Field(ge=0)