from typing import Any
from shared.audit.repository import insert_audit_log, list_audit_logs_for_entity
from shared.audit.schemas import AuditEventCreate


def record_audit_event(
    *,
    actor_id: str,
    action: str,
    entity_type: str,
    entity_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    event = AuditEventCreate(
        actor_id=actor_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata=metadata or {},
    )
    return insert_audit_log(event)


def get_entity_audit_trail(
    *,
    entity_type: str,
    entity_id: str,
    limit: int = 50,
) -> list[dict[str, Any]]:
    return list_audit_logs_for_entity(
        entity_type=entity_type,
        entity_id=entity_id,
        limit=limit,
    )