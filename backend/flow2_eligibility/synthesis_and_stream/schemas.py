from typing import Self
from pydantic import BaseModel, ConfigDict, Field, model_validator
from flow2_eligibility.mcp_business_registry.schemas import UdyamBusinessProfile


class EligibilityCheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    udyam_number: str | None = Field(default=None, min_length=5)
    business_profile: UdyamBusinessProfile | None = None
    question: str = Field(min_length=3)
    scheme_code: str | None = None
    top_k: int = Field(default=6, ge=1, le=20)

    @model_validator(mode="after")
    def require_business_source(self) -> Self:
        if (self.udyam_number is None) == (self.business_profile is None):
            raise ValueError(
                "Provide either a Udyam number or a custom business profile."
            )
        return self


class CitationSummary(BaseModel):
    chunk_id: int
    circular_no: str
    circular_title: str
    clause_ref: str | None = None
    rrf_score: float