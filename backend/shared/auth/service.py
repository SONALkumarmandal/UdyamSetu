from typing import Any

from shared.auth import repository
from shared.auth.schemas import AuthResponse, PublicUser
from shared.auth.security import create_access_token, new_session_id


def issue_auth_response(user_row: dict[str, Any]) -> AuthResponse:
    user = PublicUser.model_validate(user_row)
    session_id = new_session_id()
    access_token, expires_at = create_access_token(
        user_id=user.id,
        session_id=session_id,
    )
    repository.create_auth_session(
        session_id=session_id,
        user_id=user.id,
        expires_at=expires_at,
    )
    return AuthResponse(access_token=access_token, user=user)
