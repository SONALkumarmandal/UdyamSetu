import json
from typing import Any
import redis
from shared.config.settings import settings

_redis_client: redis.Redis | None = None
INGESTION_QUEUE_KEY = "msme:flow1:ingestion_jobs"


def get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_timeout=30,
        )
    return _redis_client

def enqueue_ingestion_job(payload: dict[str, Any]) -> None:
    client = get_redis_client()
    client.rpush(INGESTION_QUEUE_KEY, json.dumps(payload))