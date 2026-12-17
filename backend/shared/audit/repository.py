import json
from typing import Any
from shared.audit.schemas import AuditEventCreate
from shared.db.session import get_db_cursor


def insert_audit_log(event: AuditEventCreate) -> dict[str, Any]:
    with get_db_cursor() as cur:
        cur.execute(
            """
            INSERT INTO audit_logs (
                actor_id,
                action,
                entity_type,
                entity_id,
                metadata
            )
            VALUES (%s, %s, %s, %s, %s::jsonb)
            RETURNING id, actor_id, action, entity_type, entity_id, metadata, created_at
            """,
            (
                event.actor_id,
                event.action,
                event.entity_type,
                event.entity_id,
                json.dumps(event.metadata),
            ),
        )
        row = cur.fetchone()
        if row is None:
            raise RuntimeError("Failed to insert audit log entry.")
        return dict(row)


def list_audit_logs_for_entity(
    *,
    entity_type: str,
    entity_id: str,
    limit: int = 50,
) -> list[dict[str, Any]]:
    with get_db_cursor() as cur:
        cur.execute(
            """
            SELECT id, actor_id, action, entity_type, entity_id, metadata, created_at
            FROM audit_logs
            WHERE entity_type = %s
              AND entity_id = %s
            ORDER BY created_at DESC, id DESC
            LIMIT %s
            """,
            (entity_type, entity_id, limit),
        )
        return [dict(r) for r in cur.fetchall()]