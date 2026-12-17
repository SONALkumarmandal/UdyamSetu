from fastapi import APIRouter, Depends, HTTPException, status

from shared.auth import repository
from shared.auth.dependencies import get_current_user
from shared.auth.schemas import (
    AuthResponse,
    AuthenticatedUser,
    GoogleLoginRequest,
    LoginRequest,
    PublicUser,
    RegisterRequest,
)
from shared.auth.security import (
    burn_password_check,
    hash_password,
    GoogleProviderUnavailable,
    verify_google_credential,
    verify_password,
)
from shared.auth.service import (
    GoogleAccountConflict,
    get_or_create_google_user,
    issue_auth_response,
)
from shared.config.settings import settings

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: RegisterRequest) -> AuthResponse:
    email = str(payload.email).strip().lower()
    user = repository.create_email_user(
        email,
        hash_password(payload.password.get_secret_value()),
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )
    return issue_auth_response(user)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest) -> AuthResponse:
    email = str(payload.email).strip().lower()
    user = repository.find_user_by_email(email)
    password = payload.password.get_secret_value()

    if user is None or not user["is_active"] or not user.get("password_hash"):
        burn_password_check(password)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not verify_password(password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    return issue_auth_response(user)


@router.post("/google", response_model=AuthResponse)
def google_login(payload: GoogleLoginRequest) -> AuthResponse:
    if not settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google sign-in is not configured.",
        )
    try:
        subject, email = verify_google_credential(
            payload.credential.get_secret_value()
        )
        user = get_or_create_google_user(email=email, subject=subject)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc
    except GoogleProviderUnavailable as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google sign-in is temporarily unavailable.",
        ) from exc
    except GoogleAccountConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    return issue_auth_response(user)


@router.get("/me", response_model=PublicUser)
def current_user(
    user: AuthenticatedUser = Depends(get_current_user),
) -> PublicUser:
    return PublicUser.model_validate(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    user: AuthenticatedUser = Depends(get_current_user),
) -> None:
    repository.revoke_auth_session(user.session_id)
