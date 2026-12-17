import json
from flow2_eligibility.hybrid_retrieval.schemas import RetrievedClause
from flow2_eligibility.mcp_business_registry.schemas import UdyamBusinessProfile

SYSTEM_PROMPT = """You are an MSME circular, subsidy, and grant guidance assistant.
Evaluate the request using ONLY:
1. Facts provided in the business profile.
2. The provided active circular clauses.

Write clear Markdown using these sections:
## Assessment
State Eligible, Partially eligible, Not eligible, or Insufficient information, with a brief explanation.
## Why it may fit
Use concise bullet points to connect known business facts to specific policy criteria.
## Gaps to confirm
List missing facts, documents, or unclear rules. Treat null or omitted profile values as unknown, not as false or zero.
## Relevant policy references
Cite each supporting circular number and clause reference. If no clauses were retrieved, say that the assessment cannot be grounded in policy references.
## Suggested next steps
Give practical steps without implying approval or guaranteed eligibility.

Do not invent thresholds, dates, scheme rules, or business facts. Do not claim eligibility when the retrieved clauses do not support it. Avoid tables; use short paragraphs and bullets."""


def build_eligibility_user_prompt(
    *,
    question: str,
    profile: UdyamBusinessProfile,
    clauses: list[RetrievedClause],
) -> str:
    profile_json = json.dumps(profile.model_dump(), indent=2)
    formatted_clauses = []
    for idx, c in enumerate(clauses, start=1):
        formatted_clauses.append(
            f"[{idx}] Circular: {c.circular_no} | Title: {c.circular_title} | "
            f"Clause: {c.clause_ref or 'N/A'} | Effective: {c.effective_date or 'N/A'}\n"
            f"{c.content}"
        )
    clauses_block = (
        "\n\n".join(formatted_clauses)
        if formatted_clauses
        else "No matching active clauses found."
    )

    return (
        f"USER QUESTION:\n{question}\n\n"
        f"UDYAM BUSINESS PROFILE:\n{profile_json}\n\n"
        f"RETRIEVED ACTIVE CIRCULAR CLAUSES:\n{clauses_block}"
    )