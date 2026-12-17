import base64
import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

from shared.config.settings import settings

PASSWORD_HASH_ITERATIONS = 600_000
PASSWORD_HASH_ALGORITHM = "pbkdf2_sha256"
JWT_ISSUER = "msme-circular-matcher"


class GoogleProviderUnavailable(Exception):
    pass


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    return (
        f"{PASSWORD_HASH_ALGORITHM}${PASSWORD_HASH_ITERATIONS}"
        f"${_b64encode(salt)}${_b64encode(digest)}"
    )


def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        algorithm, iteration_text, salt_text, digest_text = encoded_hash.split("$")
        iterations = int(iteration_text)
        salt = _b64decode(salt_text)
        expected_digest = _b64decode(digest_text)
    except (AttributeError, ValueError):
        return False

    if (
        algorithm != PASSWORD_HASH_ALGORITHM
        or not 100_000 <= iterations <= PASSWORD_HASH_ITERATIONS
        or len(salt) != 16
        or len(expected_digest) != 32
    ):
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(actual_digest, expected_digest)


def burn_password_check(password: str) -> None:
    hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        b"\0" * 16,
        PASSWORD_HASH_ITERATIONS,
    )


def create_access_token(
    *,
    user_id: int,
    session_id: str,
) -> tuple[str, datetime]:
    issued_at = datetime.now(timezone.utc)
    expires_at = issued_at + timedelta(minutes=settings.jwt_token_ttl_minutes)
    token = jwt.encode(
        {
            "sub": str(user_id),
            "jti": session_id,
            "iat": issued_at,
            "exp": expires_at,
            "iss": JWT_ISSUER,
        },
        settings.jwt_secret_key.get_secret_value(),
        algorithm="HS256",
    )
    return token, expires_at


def decode_access_token(token: str) -> tuple[int, str] | None:
    try:
        claims: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=["HS256"],
            issuer=JWT_ISSUER,
            options={"require": ["sub", "jti", "iat", "exp", "iss"]},
        )
        user_id = int(claims["sub"])
        session_id = uuid.UUID(hex=claims["jti"]).hex
        if user_id <= 0:
            return None
        return user_id, session_id
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        return None


def verify_google_credential(credential: str) -> tuple[str, str]:
    if not settings.google_client_id:
        raise RuntimeError("Google sign-in is not configured.")

    from google.auth.exceptions import TransportError
    from google.auth.transport.requests import Request
    from google.oauth2 import id_token

    try:
        claims = id_token.verify_oauth2_token(
            credential,
            Request(),
            settings.google_client_id,
        )
    except ValueError as exc:
        raise ValueError("Invalid Google credential.") from exc
    except TransportError as exc:
        raise GoogleProviderUnavailable from exc

    subject = claims.get("sub")
    email = claims.get("email")
    if not isinstance(subject, str) or not subject:
        raise ValueError("Google credential does not contain a subject.")
    if not isinstance(email, str) or not email or claims.get("email_verified") is not True:
        raise ValueError("Google account must have a verified email address.")
    return subject, email.strip().lower()


def new_session_id() -> str:
    return uuid.uuid4().hex
