import json
from collections.abc import Generator
from flow2_eligibility.hybrid_retrieval.schemas import HybridSearchQuery
from flow2_eligibility.hybrid_retrieval.service import hybrid_retrieve_clauses
from flow2_eligibility.mcp_business_registry.server import mcp_get_udyam_profile
from flow2_eligibility.synthesis_and_stream.prompt import (
    SYSTEM_PROMPT,
    build_eligibility_user_prompt,
)
from flow2_eligibility.synthesis_and_stream.schemas import EligibilityCheckRequest
from shared.audit.logger import record_audit_event
from shared.config.groq_client import get_groq_client
from shared.config.settings import settings


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def stream_eligibility_assessment(
    req: EligibilityCheckRequest,
    *,
    actor_id: str,
) -> Generator[str, None, None]:
    # 1. Use submitted facts or resolve a registered sample by Udyam number.
    profile = req.business_profile
    if profile is None:
        if req.udyam_number is None:
            raise RuntimeError("An assessment requires a business profile.")

        mcp_result = mcp_get_udyam_profile(
            udyam_number=req.udyam_number,
            actor_id=actor_id,
        )
        if not mcp_result.found or mcp_result.profile is None:
            record_audit_event(
                actor_id=actor_id,
                action="eligibility_assessment_aborted",
                entity_type="udyam_business",
                entity_id=req.udyam_number.strip().upper(),
                metadata={
                    "reason": "udyam_profile_not_found",
                    "question": req.question,
                },
            )
            yield _sse(
                "error",
                {
                    "detail": (
                        f"Udyam business profile not found for {req.udyam_number}."
                    )
                },
            )
            return
        profile = mcp_result.profile

    yield _sse("business_profile", profile.model_dump())

    # 2. Hybrid retrieval (pgvector dense + tsvector lexical via RRF)
    clauses = hybrid_retrieve_clauses(
        HybridSearchQuery(
            query_text=" ".join(
                str(part)
                for part in (
                    profile.enterprise_category,
                    profile.nic_code,
                    profile.sector,
                    profile.district,
                    profile.state,
                    req.question,
                )
                if part
            ),
            scheme_code=req.scheme_code,
            top_k=req.top_k,
        )
    )
    yield _sse(
        "citations",
        {
            "count": len(clauses),
            "items": [
                {
                    "chunk_id": c.chunk_id,
                    "circular_no": c.circular_no,
                    "circular_title": c.circular_title,
                    "clause_ref": c.clause_ref,
                    "rrf_score": round(c.rrf_score, 6),
                }
                for c in clauses
            ],
        },
    )

    # 3. Synthesize and stream answer from Groq
    user_prompt = build_eligibility_user_prompt(
        question=req.question,
        profile=profile,
        clauses=clauses,
    )
    groq = get_groq_client()
    model_name = getattr(settings, "groq_model", "qwen/qwen3.8-27b")

    stream = groq.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        stream=True,
    )

    full_response_parts: list[str] = []
    for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            full_response_parts.append(delta)
            yield _sse("token", {"text": delta})

    final_text = "".join(full_response_parts)

    # 4. Write immutable audit record for the completed eligibility assessment
    audit_row = record_audit_event(
        actor_id=actor_id,
        action="eligibility_assessment_completed",
        entity_type="udyam_business" if profile.udyam_number else "business_profile",
        entity_id=profile.udyam_number,
        metadata={
            "question": req.question,
            "scheme_code": req.scheme_code,
            "cited_chunk_ids": [c.chunk_id for c in clauses],
            "cited_circular_nos": sorted({c.circular_no for c in clauses}),
            "model": model_name,
            "response_preview": final_text[:500],
        },
    )
    yield _sse("done", {"audit_log_id": audit_row["id"]})