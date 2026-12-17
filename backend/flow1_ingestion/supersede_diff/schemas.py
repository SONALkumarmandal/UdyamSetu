from pydantic import BaseModel, Field


class SupersedeRequest(BaseModel):
    new_circular_id: int = Field(gt=0)
    old_circular_id: int = Field(gt=0)
    reason: str | None = None


class SupersedeResult(BaseModel):
    new_circular_id: int
    old_circular_id: int
    superseded_circular_updated: bool
    deactivated_chunks_count: int