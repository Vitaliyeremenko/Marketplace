from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.api.dependencies import get_user_service
from app.application.user_service import UserService
from app.domain.entities.user import User
from app.infrastructure.postgres.user_repository import (
    UserAlreadyExistsError,
    UserNotFoundError,
)

router = APIRouter(prefix="/users", tags=["users"])


class CreateUserRequest(BaseModel):
    username: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=256)
    roles: list[str] = Field(default_factory=lambda: ["customer"])


class UpdateUserRequest(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=256)
    roles: list[str] | None = None
    isActive: bool | None = None


class UserResponse(BaseModel):
    id: str
    username: str
    roles: list[str]
    isActive: bool
    createdAt: str
    updatedAt: str


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: CreateUserRequest,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    try:
        user = await user_service.create_user(
            username=payload.username,
            password=payload.password,
            roles=tuple(payload.roles),
        )
    except UserAlreadyExistsError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    return to_response(user)


@router.get("", response_model=list[UserResponse])
async def list_users(
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    users = await user_service.list_users()
    return [to_response(user) for user in users]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    user = await user_service.get_user(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return to_response(user)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    payload: UpdateUserRequest,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    try:
        user = await user_service.update_user(
            user_id=user_id,
            username=payload.username,
            password=payload.password,
            roles=tuple(payload.roles) if payload.roles is not None else None,
            is_active=payload.isActive,
        )
    except UserNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except UserAlreadyExistsError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    return to_response(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    try:
        await user_service.delete_user(user_id)
    except UserNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


def to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        username=user.username,
        roles=list(user.roles),
        isActive=user.is_active,
        createdAt=user.created_at.isoformat(),
        updatedAt=user.updated_at.isoformat(),
    )
