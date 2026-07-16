from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_buyer_service
from app.api.dto.account_profile_dto import BuyerResponseDto, CreateBuyerDto, UpdateBuyerDto
from app.application.account_profile_service import BuyerService

router = APIRouter(prefix="/buyers", tags=["buyers"])


@router.post("", response_model=BuyerResponseDto, status_code=status.HTTP_201_CREATED)
async def create_buyer(
        payload: CreateBuyerDto,
        buyer_service: Annotated[BuyerService, Depends(get_buyer_service)]
):
    return await buyer_service.create_buyer(payload)


@router.get("", response_model=list[BuyerResponseDto])
async def list_buyers(buyer_service: Annotated[BuyerService, Depends(get_buyer_service)]):
    return await buyer_service.list_buyers()


@router.get("/{buyer_id}", response_model=BuyerResponseDto)
async def get_buyer(
        buyer_id: str,
        buyer_service: Annotated[BuyerService, Depends(get_buyer_service)]
):
    return await buyer_service.get_buyer(buyer_id)


@router.patch("/{buyer_id}", response_model=BuyerResponseDto)
async def update_buyer(
        buyer_id: str,
        payload: UpdateBuyerDto,
        buyer_service: Annotated[BuyerService, Depends(get_buyer_service)]
):
    return await buyer_service.update_buyer(buyer_id, payload)


@router.delete("/{buyer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_buyer(
        buyer_id: str,
        buyer_service: Annotated[BuyerService, Depends(get_buyer_service)]
):
    await buyer_service.delete_buyer(buyer_id)
