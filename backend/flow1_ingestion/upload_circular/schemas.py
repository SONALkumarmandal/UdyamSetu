from datetime import date, datetime
from pydantic import BaseModel, Field


class CircularUploadResponse(BaseModel):
    circular_id: int
    job_id: int | None
    circular_no: str
    title: str
    content_hash: str
    job_status: str
    duplicate: bool = Field(
        default=False,
        description="True if a circular with the same SHA-256 content_hash already existed",
    )
    created_at: datetime


class CircularDetailResponse(BaseModel):
    id: int
    circular_no: str
    title: str
    authority: str | None = None
    scheme_code: str | None = None
    effective_date: date | None = None
    content_hash: str
    is_superseded: bool
    created_at: datetime