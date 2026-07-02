from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from app.api.dependencies import get_product_service
from app.api.dto.product_dto import CreateProductDto, UpdateProductDto
from app.application.product_service import ProductService
from app.domain.entities.product import Product

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[Product])
async def list_products(
    product_service: Annotated[ProductService, Depends(get_product_service)],
):
    return await product_service.list_products()


@router.get("/{product_id}", response_model=Product)
async def get_product(
    product_id: Annotated[str, Path(min_length=1)],
    product_service: Annotated[ProductService, Depends(get_product_service)],
):
    return await product_service.get_product(product_id)


@router.post("", response_model=Product)
async def post_product(
    product: CreateProductDto,
    product_service: Annotated[ProductService, Depends(get_product_service)],
):
    return await product_service.create_product(product)


@router.put("/{product_id}", response_model=Product)
async def put_product(
    product_id: Annotated[str, Path(min_length=1)],
    product: UpdateProductDto,
    product_service: Annotated[ProductService, Depends(get_product_service)],
):
    return await product_service.update_product(product_id, product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: Annotated[str, Path(min_length=1)],
    product_service: Annotated[ProductService, Depends(get_product_service)],
):
    await product_service.delete_product(product_id)
