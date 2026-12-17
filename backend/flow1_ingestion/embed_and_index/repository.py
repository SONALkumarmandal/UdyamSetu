from typing import Sequence
from flow1_ingestion.parse_and_chunk.schemas import CircularChunkDraft
from shared.db.session import get_db_cursor


def insert_circular_chunks(
    circular_id: int,
    chunks: Sequence[CircularChunkDraft],
    embeddings: Sequence[Sequence[float]],
    *,
    is_active: bool = True,
) -> int:
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings must have the same length.")

    if not chunks:
        return 0

    rows = [
        (
            circular_id,
            chunk.clause_ref,
            chunk.chunk_index,
            chunk.content,
            list(vector),
            is_active,
        )
        for chunk, vector in zip(chunks, embeddings)
    ]

    with get_db_cursor() as cur:
        cur.executemany(
            """
            INSERT INTO circular_chunks (
                circular_id,
                clause_ref,
                chunk_index,
                content,
                embedding,
                is_active
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            rows,
        )

    return len(rows)