from typing import Any
from shared.db.session import get_db_cursor


def search_dense_chunks(
    *,
    query_embedding: list[float],
    scheme_code: str | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    scheme_filter = "AND circ.scheme_code = %s" if scheme_code else ""
    params: list[Any] = [query_embedding]
    if scheme_code:
        params.append(scheme_code)
    params.append(limit)

    sql = f"""
        SELECT
            c.id AS chunk_id,
            c.circular_id,
            circ.circular_no,
            circ.title AS circular_title,
            circ.scheme_code,
            circ.effective_date,
            c.clause_ref,
            c.content,
            ROW_NUMBER() OVER (ORDER BY c.embedding <=> %s::vector ASC, c.id ASC) AS dense_rank
        FROM circular_chunks c
        JOIN circulars circ ON circ.id = c.circular_id
        WHERE c.is_active = TRUE
          AND circ.is_superseded = FALSE
          AND c.embedding IS NOT NULL
          {scheme_filter}
        ORDER BY c.embedding <=> %s::vector ASC, c.id ASC
        LIMIT %s
    """
    # Place query_embedding for both SELECT rank and ORDER BY
    full_params: list[Any] = [query_embedding]
    if scheme_code:
        full_params.append(scheme_code)
    full_params.append(query_embedding)
    full_params.append(limit)

    with get_db_cursor() as cur:
        cur.execute(sql, full_params)
        return [dict(row) for row in cur.fetchall()]


def search_lexical_chunks(
    *,
    query_text: str,
    scheme_code: str | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    scheme_filter = "AND circ.scheme_code = %s" if scheme_code else ""
    params: list[Any] = [query_text, query_text]
    if scheme_code:
        params.append(scheme_code)
    params.extend([query_text, limit])

    sql = f"""
        SELECT
            c.id AS chunk_id,
            c.circular_id,
            circ.circular_no,
            circ.title AS circular_title,
            circ.scheme_code,
            circ.effective_date,
            c.clause_ref,
            c.content,
            ROW_NUMBER() OVER (
                ORDER BY ts_rank_cd(c.tsv, plainto_tsquery('english', %s)) DESC, c.id ASC
            ) AS lexical_rank
        FROM circular_chunks c
        JOIN circulars circ ON circ.id = c.circular_id
        WHERE c.is_active = TRUE
          AND circ.is_superseded = FALSE
          AND c.tsv IS NOT NULL
          AND c.tsv @@ plainto_tsquery('english', %s)
          {scheme_filter}
        ORDER BY ts_rank_cd(c.tsv, plainto_tsquery('english', %s)) DESC, c.id ASC
        LIMIT %s
    """

    with get_db_cursor() as cur:
        cur.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]