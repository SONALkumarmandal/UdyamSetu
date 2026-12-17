from fastapi import APIRouter, Depends, HTTPException, status

from shared.auth import repository
from shared.auth.dependencies import get_current_user
from shared.auth.schemas import (
    AuthResponse,
    AuthenticatedUser,
    LoginRequest,
    PublicUser,
    RegisterRequest,
)
from shared.auth.security import (
    burn_password_check,
    hash_password,
    verify_password,
)
from shared.auth.service import issue_auth_response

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
