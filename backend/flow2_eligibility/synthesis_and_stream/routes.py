from typing import Annotated
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from flow2_eligibility.mcp_business_registry.server import mcp_list_udyam_profiles
from flow2_eligibility.synthesis_and_stream.schemas import EligibilityCheckRequest
from flow2_eligibility.synthesis_and_stream.service import stream_eligibility_assessment
from shared.auth.dependencies import get_current_user
from shared.auth.schemas import AuthenticatedUser

router = APIRouter(prefix="/api/eligibility", tags=["Flow 2: Eligibility Matching"])


@router.get("/businesses")
def list_available_businesses(
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    state: str | None = None,
    enterprise_category: str | None = None,
):
    return {
        "items": mcp_list_udyam_profiles(
            state=state,
            enterprise_category=enterprise_category,
        )
    }


@router.post("/stream")
def check_eligibility_stream(
    payload: EligibilityCheckRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
):
    return StreamingResponse(
        stream_eligibility_assessment(payload, actor_id=str(current_user.email)),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )