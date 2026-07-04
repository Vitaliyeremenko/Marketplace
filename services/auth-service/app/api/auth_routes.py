from typing import Annotated

from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel

from app.api.dependencies import get_auth_service
from app.application.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    accessToken: str
    tokenType: str = "Bearer"
    expiresAt: str
    userId: str
    username: str
    roles: list[str]


class LogoutResponse(BaseModel):
    status: str


@router.post("/login", response_model=LoginResponse)
async def login(
    payload: LoginRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    user, access_token, expires_at = await auth_service.login(
        payload.username,
        payload.password,
    )

    return LoginResponse(
        accessToken=access_token,
        expiresAt=expires_at,
        userId=user.id,
        username=user.username,
        roles=list(user.roles),
    )


@router.post("/logout", response_model=LogoutResponse)
def logout(
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    authorization: Annotated[str | None, Header()] = None,
):
    token = auth_service.extract_bearer_token(authorization)
    auth_service.logout(token)
    return LogoutResponse(status="logged_out")
