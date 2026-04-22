"""Authentication endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.api.deps import CurrentUserDep, DbSession, get_client_ip
from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.schemas.auth import CurrentUser, LoginRequest, TokenResponse
from app.services.audit import record_event

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: DbSession) -> TokenResponse:
    user = db.query(User).filter(User.email == payload.email).one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password):
        record_event(
            db,
            user=None,
            action="LOGIN_FAILURE",
            resource="auth",
            resource_id=payload.email,
            ip_address=get_client_ip(request),
            details="Invalid credentials",
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User disabled")

    token = create_access_token(subject=user.email, role=user.role)
    record_event(
        db,
        user=user,
        action="LOGIN_SUCCESS",
        resource="auth",
        resource_id=str(user.id),
        ip_address=get_client_ip(request),
    )
    return TokenResponse(
        access_token=token, role=user.role, email=user.email, full_name=user.full_name
    )


@router.get("/me", response_model=CurrentUser)
def me(user: CurrentUserDep) -> CurrentUser:
    return CurrentUser(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
    )
