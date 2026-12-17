from typing import Sequence
from flow1_ingestion.embed_and_index.embedder import embed_texts
from flow1_ingestion.embed_and_index.repository import insert_circular_chunks
from flow1_ingestion.parse_and_chunk.schemas import CircularChunkDraft


def embed_and_index_chunks(
    circular_id: int,
    chunks: Sequence[CircularChunkDraft],
    *,
    dimensions: int = 1536,
    is_active: bool = True,
) -> int:
    if not chunks:
        return 0

    texts = [
        f"{chunk.clause_ref}\n{chunk.content}" if chunk.clause_ref else chunk.content
        for chunk in chunks
    ]
    vectors = embed_texts(texts, dimensions=dimensions)
    return insert_circular_chunks(
        circular_id=circular_id,
        chunks=chunks,
        embeddings=vectors,
        is_active=is_active,
    )