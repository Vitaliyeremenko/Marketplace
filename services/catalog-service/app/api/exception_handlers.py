from fastapi import Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import ProductNotFoundError


async def product_not_found_handler(
    request: Request,
    exc: ProductNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={
            "message": str(exc),
            "product_id": exc.product_id,
        },
    )
