from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

EnterpriseCategory = Literal["Micro", "Small", "Medium"]


class UdyamBusinessProfile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    udyam_number: str | None = Field(default=None, min_length=5, max_length=40)
    business_name: str = Field(min_length=1, max_length=200)
    enterprise_category: EnterpriseCategory
    nic_code: str | None = Field(default=None, min_length=2, max_length=20)
    sector: str = Field(min_length=1, max_length=120)
    state: str = Field(min_length=1, max_length=100)
    district: str | None = Field(default=None, max_length=100)
    investment_inr: float | None = Field(default=None, ge=0)
    annual_turnover_inr: float | None = Field(default=None, ge=0)
    employee_count: int | None = Field(default=None, ge=0)
    women_owned: bool | None = None
    sc_st_owned: bool | None = None
    export_oriented: bool | None = None
    active_gst_and_udyam: bool | None = None


class McpToolResult(BaseModel):
    tool_name: str
    udyam_number: str
    found: bool
    profile: UdyamBusinessProfile | None = None
    summary_facts: dict[str, Any] = Field(default_factory=dict)