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


class GoogleAccountConflict(Exception):
    pass


def get_or_create_google_user(
    *,
    email: str,
    subject: str,
) -> dict[str, Any]:
    existing_subject = repository.find_user_by_google_subject(subject)
    if existing_subject is not None:
        if not existing_subject["is_active"]:
            raise PermissionError("This account is inactive.")
        return existing_subject

    existing_email = repository.find_user_by_email(email)
    if existing_email is not None:
        if not existing_email["is_active"]:
            raise PermissionError("This account is inactive.")
        linked_subject = existing_email.get("google_sub")
        if linked_subject and linked_subject != subject:
            raise GoogleAccountConflict(
                "This email is already linked to a different Google account."
            )
        linked = repository.link_google_subject(existing_email["id"], subject)
        if linked is not None:
            if not linked["is_active"]:
                raise PermissionError("This account is inactive.")
            return linked

        existing_subject = repository.find_user_by_google_subject(subject)
        if existing_subject is not None and existing_subject["email"] == email:
            if not existing_subject["is_active"]:
                raise PermissionError("This account is inactive.")
            return existing_subject
        raise GoogleAccountConflict("This Google account could not be linked.")

    created = repository.create_google_user(email, subject)
    if created is not None:
        return created

    existing_subject = repository.find_user_by_google_subject(subject)
    if existing_subject is not None and existing_subject["email"] == email:
        if not existing_subject["is_active"]:
            raise PermissionError("This account is inactive.")
        return existing_subject
    raise GoogleAccountConflict("This Google account could not be created.")
