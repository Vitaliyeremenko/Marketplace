from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_seller_service
from app.api.dto.account_profile_dto import CreateSellerDto, SellerResponseDto, UpdateSellerDto
from app.application.account_profile_service import SellerService

router = APIRouter(prefix="/sellers", tags=["sellers"])


@router.post("", response_model=SellerResponseDto, status_code=status.HTTP_201_CREATED)
async def create_seller(
        payload: CreateSellerDto,
        seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    return await seller_service.create_seller(payload)


@router.get("", response_model=list[SellerResponseDto])
async def list_sellers(seller_service: Annotated[SellerService, Depends(get_seller_service)]):
    return await seller_service.list_sellers()


@router.get("/{seller_id}", response_model=SellerResponseDto)
async def get_seller(
        seller_id: str,
        seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    return await seller_service.get_seller(seller_id)


@router.patch("/{seller_id}", response_model=SellerResponseDto)
async def update_seller(
        seller_id: str,
        payload: UpdateSellerDto,
        seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    return await seller_service.update_seller(seller_id, payload)


@router.delete("/{seller_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_seller(
        seller_id: str,
        seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    await seller_service.delete_seller(seller_id)
