from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr

UserRole = Literal["admin", "user"]


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: SecretStr = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: SecretStr = Field(min_length=1, max_length=128)


class GoogleLoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    credential: SecretStr = Field(min_length=1, max_length=12000)


class PublicUser(BaseModel):
    id: int
    email: EmailStr
    role: UserRole
    created_at: datetime


class AuthenticatedUser(PublicUser):
    session_id: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: PublicUser


class CircularManagementItem(BaseModel):
    id: int
    circular_no: str
    title: str
    scheme_code: str | None = None
    effective_date: date | None = None
    is_superseded: bool
    superseded_by_id: int | None = None
    job_status: str | None = None
    job_attempts: int | None = None
    created_at: datetime


class CircularSupersedeRequest(BaseModel):
    new_circular_id: int = Field(gt=0)
    old_circular_id: int = Field(gt=0)
    reason: str | None = Field(default=None, max_length=1000)


class CircularSupersedeResponse(BaseModel):
    new_circular_id: int
    old_circular_id: int
    superseded_circular_updated: bool
    deactivated_chunks_count: int
