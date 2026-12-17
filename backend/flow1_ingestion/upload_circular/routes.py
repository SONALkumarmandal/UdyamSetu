from datetime import date
from typing import Any
from typing import Annotated
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from flow1_ingestion.upload_circular.deduplicator import (
    compute_content_hash,
    find_existing_circular_by_hash,
)
from flow1_ingestion.upload_circular.repository import (
    create_circular_and_job,
    list_circulars_for_admin,
    save_raw_circular_file,
)
from flow1_ingestion.supersede_diff.repository import apply_circular_supersede
from flow1_ingestion.upload_circular.schemas import CircularUploadResponse
from shared.audit.logger import record_audit_event
from shared.auth.dependencies import require_admin
from shared.auth.schemas import (
    AuthenticatedUser,
    CircularManagementItem,
    CircularSupersedeRequest,
    CircularSupersedeResponse,
)
from shared.queue.redis_client import enqueue_ingestion_job

router = APIRouter(prefix="/api/circulars", tags=["Flow 1: Upload Circular"])


@router.get("", response_model=list[CircularManagementItem])
def get_circulars(
    _: Annotated[AuthenticatedUser, Depends(require_admin)],
) -> list[dict[str, Any]]:
    return list_circulars_for_admin()


@router.post(
    "",
    response_model=CircularUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_circular(
    current_user: Annotated[AuthenticatedUser, Depends(require_admin)],
    file: UploadFile = File(...),
    circular_no: str = Form(...),
    title: str = Form(...),
    authority: str | None = Form(default=None),
    scheme_code: str | None = Form(default=None),
    effective_date: date | None = Form(default=None),
):
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    content_hash = compute_content_hash(raw_bytes)
    existing = find_existing_circular_by_hash(content_hash)
    if existing is not None:
        return CircularUploadResponse(
            circular_id=existing["id"],
            job_id=None,
            circular_no=existing["circular_no"],
            title=existing["title"],
            content_hash=existing["content_hash"],
            job_status="duplicate_skipped",
            duplicate=True,
            created_at=existing["created_at"],
        )

    file_path = save_raw_circular_file(
        content_hash=content_hash,
        filename=file.filename or "circular.pdf",
        raw_bytes=raw_bytes,
    )

    record = create_circular_and_job(
        circular_no=circular_no.strip(),
        title=title.strip(),
        authority=authority.strip() if authority else None,
        scheme_code=scheme_code.strip() if scheme_code else None,
        effective_date=effective_date,
        content_hash=content_hash,
    )

    enqueue_ingestion_job(
        {
            "job_id": record["job_id"],
            "circular_id": record["id"],
            "content_hash": content_hash,
            "file_path": file_path,
        }
    )

    record_audit_event(
        actor_id=str(current_user.email),
        action="circular_uploaded",
        entity_type="circular",
        entity_id=str(record["id"]),
        metadata={"circular_no": record["circular_no"]},
    )

    return CircularUploadResponse(
        circular_id=record["id"],
        job_id=record["job_id"],
        circular_no=record["circular_no"],
        title=record["title"],
        content_hash=record["content_hash"],
        job_status=record["job_status"],
        duplicate=False,
        created_at=record["created_at"],
    )


@router.post(
    "/supersede",
    response_model=CircularSupersedeResponse,
)
def supersede_circular(
    payload: CircularSupersedeRequest,
    current_user: Annotated[AuthenticatedUser, Depends(require_admin)],
) -> CircularSupersedeResponse:
    if payload.new_circular_id == payload.old_circular_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A circular cannot supersede itself.",
        )

    updated, deactivated_count = apply_circular_supersede(
        new_circular_id=payload.new_circular_id,
        old_circular_id=payload.old_circular_id,
    )
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                "Both circulars must exist and the replacement must have completed "
                "ingestion before superseding."
            ),
        )

    record_audit_event(
        actor_id=str(current_user.email),
        action="circular_superseded",
        entity_type="circular",
        entity_id=str(payload.old_circular_id),
        metadata={
            "new_circular_id": payload.new_circular_id,
            "reason": payload.reason,
        },
    )
    return CircularSupersedeResponse(
        new_circular_id=payload.new_circular_id,
        old_circular_id=payload.old_circular_id,
        superseded_circular_updated=updated,
        deactivated_chunks_count=deactivated_count,
    )