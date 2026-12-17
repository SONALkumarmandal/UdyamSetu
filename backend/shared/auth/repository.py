from datetime import datetime
from typing import Any
from uuid import UUID

from shared.db.session import get_db_cursor

USER_COLUMNS = "id, email, role, is_active, created_at"


def create_email_user(email: str, password_hash: str) -> dict[str, Any] | None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            INSERT INTO auth_users (email, password_hash, role)
            VALUES (%s, %s, 'user')
            ON CONFLICT (email) DO NOTHING
            RETURNING id, email, role, is_active, created_at
            """,
            (email, password_hash),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def find_user_by_email(email: str) -> dict[str, Any] | None:
    with get_db_cursor() as cur:
        cur.execute(
            f"""
            SELECT {USER_COLUMNS}, password_hash, google_sub
            FROM auth_users
            WHERE email = %s
            """,
            (email,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def find_user_by_google_subject(subject: str) -> dict[str, Any] | None:
    with get_db_cursor() as cur:
        cur.execute(
            f"""
            SELECT {USER_COLUMNS}
            FROM auth_users
            WHERE google_sub = %s
            """,
            (subject,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def link_google_subject(user_id: int, subject: str) -> dict[str, Any] | None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            UPDATE auth_users
            SET google_sub = %s
            WHERE id = %s AND google_sub IS NULL
            RETURNING id, email, role, is_active, created_at
            """,
            (subject, user_id),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def create_google_user(email: str, subject: str) -> dict[str, Any] | None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            INSERT INTO auth_users (email, google_sub, role)
            VALUES (%s, %s, 'user')
            ON CONFLICT DO NOTHING
            RETURNING id, email, role, is_active, created_at
            """,
            (email, subject),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def create_auth_session(
    *,
    session_id: str,
    user_id: int,
    expires_at: datetime,
) -> None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            DELETE FROM auth_sessions
            WHERE expires_at < NOW() - INTERVAL '30 days'
               OR revoked_at < NOW() - INTERVAL '30 days'
            """
        )
        cur.execute(
            """
            INSERT INTO auth_sessions (id, user_id, expires_at)
            VALUES (%s, %s, %s)
            """,
            (UUID(hex=session_id), user_id, expires_at),
        )


def find_user_for_session(
    *,
    session_id: str,
    user_id: int,
) -> dict[str, Any] | None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            SELECT u.id, u.email, u.role, u.created_at, s.id AS session_id
            FROM auth_sessions s
            JOIN auth_users u ON u.id = s.user_id
            WHERE s.id = %s
              AND s.user_id = %s
              AND s.revoked_at IS NULL
              AND s.expires_at > NOW()
              AND u.is_active = TRUE
            """,
            (UUID(hex=session_id), user_id),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def revoke_auth_session(session_id: str) -> None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            UPDATE auth_sessions
            SET revoked_at = NOW()
            WHERE id = %s AND revoked_at IS NULL
            """,
            (UUID(hex=session_id),),
        )


def ensure_bootstrap_admin(
    *,
    email: str,
    password_hash: str,
) -> None:
    with get_db_cursor() as cur:
        cur.execute(
            """
            INSERT INTO auth_users (email, password_hash, role)
            VALUES (%s, %s, 'admin')
            ON CONFLICT (email) DO NOTHING
            RETURNING role
            """,
            (email, password_hash),
        )
        row = cur.fetchone()
        if row is not None:
            return

        cur.execute(
            "SELECT role FROM auth_users WHERE email = %s",
            (email,),
        )
        existing = cur.fetchone()

    if existing is None or existing["role"] != "admin":
        raise RuntimeError(
            "Bootstrap admin email already belongs to a non-admin account. "
            "Configure a different BOOTSTRAP_ADMIN_EMAIL."
        )
