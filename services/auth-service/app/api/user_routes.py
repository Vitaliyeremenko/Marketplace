from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_user_service
from app.api.dto.user_dto import CreateUserDto, UpdateUserDto, UserResponseDto
from app.application.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserResponseDto, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: CreateUserDto,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    return await user_service.create_user(
        username=payload.username,
        password=payload.password,
        roles=tuple(payload.roles),
    )


@router.get("", response_model=list[UserResponseDto])
async def list_users(
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    return await user_service.list_users()


@router.get("/{user_id}", response_model=UserResponseDto)
async def get_user(
    user_id: str,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    return await user_service.get_user(user_id)


@router.patch("/{user_id}", response_model=UserResponseDto)
async def update_user(
    user_id: str,
    payload: UpdateUserDto,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    return await user_service.update_user(
        user_id=user_id,
        username=payload.username,
        password=payload.password,
        roles=tuple(payload.roles) if payload.roles is not None else None,
        is_active=payload.isActive,
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    await user_service.delete_user(user_id)
