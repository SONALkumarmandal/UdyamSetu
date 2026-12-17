import json
import time
from typing import Any
import redis
from flow1_ingestion.embed_and_index.service import embed_and_index_chunks
from flow1_ingestion.parse_and_chunk.service import parse_and_chunk_circular
from shared.db.session import get_db_cursor
from shared.queue.redis_client import INGESTION_QUEUE_KEY, get_redis_client

def _set_job_status(
    job_id: int,
    status: str,
    *,
    increment_attempt: bool = False,
    error_detail: str | None = None,
) -> None:
    attempt_clause = ", attempts = attempts + 1" if increment_attempt else ""
    with get_db_cursor() as cur:
        cur.execute(
            f"""
            UPDATE ingestion_jobs
            SET status = %s
                {attempt_clause},
                error_detail = %s,
                updated_at = NOW()
            WHERE id = %s
            """,
            (status, error_detail, job_id),
        )


def process_ingestion_job(payload: dict[str, Any]) -> None:
    job_id = int(payload["job_id"])
    circular_id = int(payload["circular_id"])
    file_path = str(payload["file_path"])

    _set_job_status(job_id, "processing", increment_attempt=True, error_detail=None)

    try:
        chunks = parse_and_chunk_circular(file_path)
        if not chunks:
            raise ValueError("No text or chunks could be extracted from circular file.")

        inserted_count = embed_and_index_chunks(
            circular_id=circular_id,
            chunks=chunks,
            dimensions=1536,
            is_active=True,
        )
        if inserted_count <= 0:
            raise RuntimeError("Zero circular chunks were indexed into Neon.")

        _set_job_status(job_id, "completed", error_detail=None)

    except Exception as exc:
        detail = str(exc)[:1000]
        with get_db_cursor() as cur:
            cur.execute(
                "SELECT attempts FROM ingestion_jobs WHERE id = %s",
                (job_id,),
            )
            row = cur.fetchone()
        attempts = int(row["attempts"]) if row else 1
        final_status = "dead_letter" if attempts >= 3 else "failed"
        _set_job_status(job_id, final_status, error_detail=detail)
        raise


def run_worker_loop(*, poll_timeout_seconds: int = 5) -> None:
    redis_client = get_redis_client()
    print(f"Flow 1 worker listening on Redis queue: {INGESTION_QUEUE_KEY}")

    while True:
        try:
            item = redis_client.blpop(INGESTION_QUEUE_KEY, timeout=poll_timeout_seconds)
        except (redis.TimeoutError, TimeoutError):
            continue

        if not item:
            continue

        _, raw_payload = item
        try:
            payload = json.loads(raw_payload)
            process_ingestion_job(payload)
            print(f"Completed ingestion job: {payload.get('job_id')}")
        except Exception as exc:
            print(f"Ingestion job error: {exc}")
            time.sleep(1)


if __name__ == "__main__":
    run_worker_loop()