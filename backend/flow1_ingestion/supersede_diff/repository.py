from shared.db.session import get_db_cursor


def apply_circular_supersede(
    *,
    new_circular_id: int,
    old_circular_id: int,
) -> tuple[bool, int]:
    if new_circular_id == old_circular_id:
        raise ValueError("A circular cannot supersede itself.")

    with get_db_cursor() as cur:
        cur.execute(
            """
            SELECT c.id
            FROM circulars c
            JOIN ingestion_jobs j ON j.circular_id = c.id
            WHERE c.id = %s
              AND c.is_superseded = FALSE
              AND j.status = 'completed'
            ORDER BY j.updated_at DESC, j.id DESC
            LIMIT 1
            """,
            (new_circular_id,),
        )
        if cur.fetchone() is None:
            return False, 0

        cur.execute(
            """
            UPDATE circulars
            SET is_superseded = TRUE,
                superseded_by_id = %s
            WHERE id = %s
              AND is_superseded = FALSE
            RETURNING id
            """,
            (new_circular_id, old_circular_id),
        )
        updated_row = cur.fetchone()
        if updated_row is None:
            return False, 0

        cur.execute(
            """
            UPDATE circular_chunks
            SET is_active = FALSE
            WHERE circular_id = %s
              AND is_active = TRUE
            RETURNING id
            """,
            (old_circular_id,),
        )
        deactivated_rows = cur.fetchall()

    return True, len(deactivated_rows)