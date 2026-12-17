import hashlib
from typing import Any
from shared.db.session import get_db_cursor


def compute_content_hash(raw_bytes: bytes) -> str:
    return hashlib.sha256(raw_bytes).hexdigest()


def find_existing_circular_by_hash(content_hash: str) -> dict[str, Any] | None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            SELECT id, circular_no, title, content_hash, is_superseded, created_at
            FROM circulars
            WHERE content_hash = %s
            """,
            (content_hash,),
        )
        return cur.fetchone()