from typing import Any
from flow2_eligibility.mcp_business_registry.registry import (
    get_business_by_udyam,
    list_businesses,
)
from flow2_eligibility.mcp_business_registry.schemas import McpToolResult
from shared.audit.logger import record_audit_event


def mcp_get_udyam_profile(
    *,
    udyam_number: str,
    actor_id: str,
) -> McpToolResult:
    profile = get_business_by_udyam(udyam_number)

    if profile is None:
        record_audit_event(
            actor_id=actor_id,
            action="mcp_tool_invoked",
            entity_type="udyam_business",
            entity_id=udyam_number.strip().upper(),
            metadata={
                "tool_name": "get_udyam_profile",
                "found": False,
            },
        )
        return McpToolResult(
            tool_name="get_udyam_profile",
            udyam_number=udyam_number.strip().upper(),
            found=False,
            profile=None,
            summary_facts={},
        )

    summary_facts: dict[str, Any] = {
        "enterprise_category": profile.enterprise_category,
        "nic_code": profile.nic_code,
        "sector": profile.sector,
        "state": profile.state,
        "district": profile.district,
        "investment_inr": profile.investment_inr,
        "annual_turnover_inr": profile.annual_turnover_inr,
        "employee_count": profile.employee_count,
        "women_owned": profile.women_owned,
        "sc_st_owned": profile.sc_st_owned,
        "export_oriented": profile.export_oriented,
        "active_gst_and_udyam": profile.active_gst_and_udyam,
    }

    record_audit_event(
        actor_id=actor_id,
        action="mcp_tool_invoked",
        entity_type="udyam_business",
        entity_id=profile.udyam_number,
        metadata={
            "tool_name": "get_udyam_profile",
            "found": True,
            "enterprise_category": profile.enterprise_category,
            "state": profile.state,
        },
    )

    return McpToolResult(
        tool_name="get_udyam_profile",
        udyam_number=profile.udyam_number,
        found=True,
        profile=profile,
        summary_facts=summary_facts,
    )


def mcp_list_udyam_profiles(
    *,
    state: str | None = None,
    enterprise_category: str | None = None,
) -> list[dict[str, Any]]:
    profiles = list_businesses(
        state=state,
        enterprise_category=enterprise_category,  # type: ignore[arg-type]
    )
    return [p.model_dump() for p in profiles]