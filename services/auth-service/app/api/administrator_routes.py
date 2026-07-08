from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_administrator_service
from app.api.dto.account_profile_dto import AdministratorResponseDto, CreateAdministratorDto, UpdateAdministratorDto
from app.application.account_profile_service import AdministratorService

router = APIRouter(prefix="/administrators", tags=["administrators"])


@router.post("", response_model=AdministratorResponseDto, status_code=status.HTTP_201_CREATED)
async def create_administrator(payload: CreateAdministratorDto, administrator_service: Annotated[AdministratorService, Depends(get_administrator_service)]):
    return await administrator_service.create_administrator(payload)


@router.get("", response_model=list[AdministratorResponseDto])
async def list_administrators(administrator_service: Annotated[AdministratorService, Depends(get_administrator_service)]):
    return await administrator_service.list_administrators()


@router.get("/{administrator_id}", response_model=AdministratorResponseDto)
async def get_administrator(administrator_id: str, administrator_service: Annotated[AdministratorService, Depends(get_administrator_service)]):
    return await administrator_service.get_administrator(administrator_id)


@router.patch("/{administrator_id}", response_model=AdministratorResponseDto)
async def update_administrator(administrator_id: str, payload: UpdateAdministratorDto, administrator_service: Annotated[AdministratorService, Depends(get_administrator_service)]):
    return await administrator_service.update_administrator(administrator_id, payload)


@router.delete("/{administrator_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_administrator(administrator_id: str, administrator_service: Annotated[AdministratorService, Depends(get_administrator_service)]):
    await administrator_service.delete_administrator(administrator_id)
