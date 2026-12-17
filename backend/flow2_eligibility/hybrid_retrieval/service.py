from flow1_ingestion.embed_and_index.embedder import embed_texts
from flow2_eligibility.hybrid_retrieval.repository import (
    search_dense_chunks,
    search_lexical_chunks,
)
from flow2_eligibility.hybrid_retrieval.schemas import (
    HybridSearchQuery,
    RetrievedClause,
)


def hybrid_retrieve_clauses(search_query: HybridSearchQuery) -> list[RetrievedClause]:
    candidate_limit = max(search_query.top_k * 3, 15)

    embedding = search_query.query_embedding
    if embedding is None:
        embedded = embed_texts([search_query.query_text])
        embedding = embedded[0] if embedded else None

    dense_rows = (
        search_dense_chunks(
            query_embedding=embedding,
            scheme_code=search_query.scheme_code,
            limit=candidate_limit,
        )
        if embedding is not None
        else []
    )
    lexical_rows = search_lexical_chunks(
        query_text=search_query.query_text,
        scheme_code=search_query.scheme_code,
        limit=candidate_limit,
    )

    fused: dict[int, dict] = {}
    k = search_query.rrf_k

    for row in dense_rows:
        chunk_id = int(row["chunk_id"])
        rank = int(row["dense_rank"])
        entry = fused.setdefault(
            chunk_id,
            {
                "chunk_id": chunk_id,
                "circular_id": int(row["circular_id"]),
                "circular_no": row["circular_no"],
                "circular_title": row["circular_title"],
                "scheme_code": row.get("scheme_code"),
                "effective_date": row.get("effective_date"),
                "clause_ref": row.get("clause_ref"),
                "content": row["content"],
                "dense_rank": rank,
                "lexical_rank": None,
                "rrf_score": 0.0,
            },
        )
        entry["dense_rank"] = rank
        entry["rrf_score"] += 1.0 / (k + rank)

    for row in lexical_rows:
        chunk_id = int(row["chunk_id"])
        rank = int(row["lexical_rank"])
        entry = fused.setdefault(
            chunk_id,
            {
                "chunk_id": chunk_id,
                "circular_id": int(row["circular_id"]),
                "circular_no": row["circular_no"],
                "circular_title": row["circular_title"],
                "scheme_code": row.get("scheme_code"),
                "effective_date": row.get("effective_date"),
                "clause_ref": row.get("clause_ref"),
                "content": row["content"],
                "dense_rank": None,
                "lexical_rank": rank,
                "rrf_score": 0.0,
            },
        )
        entry["lexical_rank"] = rank
        entry["rrf_score"] += 1.0 / (k + rank)

    ranked = sorted(
        fused.values(),
        key=lambda item: (-item["rrf_score"], item["chunk_id"]),
    )[: search_query.top_k]

    return [RetrievedClause(**item) for item in ranked]