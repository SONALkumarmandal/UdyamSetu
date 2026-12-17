import hashlib
import math
from typing import Sequence


def _deterministic_unit_vector(text: str, dim: int) -> list[float]:
    """Fallback unit-length vector generator for local plumbing tests only."""
    values: list[float] = []
    counter = 0
    while len(values) < dim:
        digest = hashlib.sha256(f"{text}:{counter}".encode("utf-8")).digest()
        for i in range(0, len(digest), 2):
            if len(values) >= dim:
                break
            raw_int = int.from_bytes(digest[i : i + 2], "big")
            centered = (raw_int / 32767.5) - 1.0
            values.append(centered)
        counter += 1

    norm = math.sqrt(sum(x * x for x in values)) or 1.0
    return [x / norm for x in values]


def embed_texts(
    texts: Sequence[str],
    *,
    dimensions: int = 1536,
    batch_size: int = 32,
) -> list[list[float]]:
    if not texts:
        return []

    embeddings: list[list[float]] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        for item in batch:
            embeddings.append(_deterministic_unit_vector(item, dimensions))

    return embeddings