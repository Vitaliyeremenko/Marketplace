from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path

from app.api.dependencies import get_product_service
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
    product = await product_service.get_product(product_id)

    if product is None:
        raise HTTPException(status_code=404, detail=f"Product {product_id} was not found")

    return product
