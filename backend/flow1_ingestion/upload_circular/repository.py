from datetime import date
from pathlib import Path
from typing import Any
from shared.db.session import get_db_cursor

STORAGE_DIR = Path(__file__).resolve().parents[2] / "storage" / "circulars"


def save_raw_circular_file(content_hash: str, filename: str, raw_bytes: bytes) -> str:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    safe_suffix = Path(filename).suffix.lower() or ".bin"
    target_path = STORAGE_DIR / f"{content_hash}{safe_suffix}"
    target_path.write_bytes(raw_bytes)
    return str(target_path)


def create_circular_and_job(
    *,
    circular_no: str,
    title: str,
    authority: str | None,
    scheme_code: str | None,
    effective_date: date | None,
    content_hash: str,
) -> dict[str, Any]:
    with get_db_cursor() as cur:
        cur.execute(
            """
            INSERT INTO circulars (
                circular_no,
                title,
                authority,
                scheme_code,
                effective_date,
                content_hash
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, circular_no, title, content_hash, created_at
            """,
            (circular_no, title, authority, scheme_code, effective_date, content_hash),
        )
        circular = cur.fetchone()
        if circular is None:
            raise RuntimeError("Failed to create circular")

        cur.execute(
            """
            INSERT INTO ingestion_jobs (circular_id, status, attempts)
            VALUES (%s, 'queued', 0)
            RETURNING id AS job_id, status AS job_status, updated_at
            """,
            (circular["id"],),
        )
        job = cur.fetchone()
        if job is None:
            raise RuntimeError("Failed to create ingestion job")

    return {
        **circular,
        "job_id": job["job_id"],
        "job_status": job["job_status"],
    }


def list_circulars_for_admin() -> list[dict[str, Any]]:
    with get_db_cursor() as cur:
        cur.execute(
            """
            SELECT
                c.id,
                c.circular_no,
                c.title,
                c.scheme_code,
                c.effective_date,
                c.is_superseded,
                c.superseded_by_id,
                job.status AS job_status,
                job.attempts AS job_attempts,
                c.created_at
            FROM circulars c
            LEFT JOIN LATERAL (
                SELECT status, attempts
                FROM ingestion_jobs
                WHERE circular_id = c.id
                ORDER BY created_at DESC, id DESC
                LIMIT 1
            ) job ON TRUE
            ORDER BY c.created_at DESC, c.id DESC
            """
        )
        return [dict(row) for row in cur.fetchall()]