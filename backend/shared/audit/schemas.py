from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class AuditEventCreate(BaseModel):
    actor_id: str = Field(min_length=1)
    action: str = Field(min_length=1)
    entity_type: str = Field(min_length=1)
    entity_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AuditLogRecord(BaseModel):
    id: int
    actor_id: str
    action: str
    entity_type: str
    entity_id: str | None = None
    metadata: dict[str, Any]
    created_at: datetime