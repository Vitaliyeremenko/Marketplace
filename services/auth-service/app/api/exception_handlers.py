from fastapi import Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import (
    AdministratorAlreadyExistsError,
    AdministratorNotFoundError,
    BuyerAlreadyExistsError,
    BuyerNotFoundError,
    InvalidBearerTokenError,
    InvalidPasswordError,
    MissingAuthorizationHeaderError,
    SellerAlreadyExistsError,
    SellerNotFoundError,
    UserAlreadyExistsError,
    UserCannotLoginError,
    UserNotFoundError,
)


async def user_already_exists_handler(
    request: Request,
    exc: UserAlreadyExistsError,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={
            "message": str(exc),
            "username": exc.username,
        },
    )


async def user_not_found_handler(
    request: Request,
    exc: UserNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={
            "message": str(exc),
            "user_id": exc.user_id,
        },
    )


async def missing_authorization_header_handler(
    request: Request,
    exc: MissingAuthorizationHeaderError,
) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"message": str(exc)},
    )


async def invalid_bearer_token_handler(
    request: Request,
    exc: InvalidBearerTokenError,
) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"message": str(exc)},
    )


async def user_cannot_login_handler(
    request: Request,
    exc: UserCannotLoginError,
) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"message": str(exc)},
    )


async def invalid_password_handler(
    request: Request,
    exc: InvalidPasswordError,
) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"message": str(exc)},
    )


async def seller_already_exists_handler(
        request: Request,
        exc: SellerAlreadyExistsError
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"message": str(exc), "username": exc.username}
    )


async def seller_not_found_handler(
        request: Request,
        exc: SellerNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"message": str(exc), "seller_id": exc.seller_id}
    )


async def buyer_already_exists_handler(
        request: Request,
        exc: BuyerAlreadyExistsError
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"message": str(exc), "username": exc.username}
    )


async def buyer_not_found_handler(
        request: Request,
        exc: BuyerNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"message": str(exc), "buyer_id": exc.buyer_id}
    )


async def administrator_already_exists_handler(
        request: Request,
        exc: AdministratorAlreadyExistsError
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"message": str(exc), "username": exc.username}
    )


async def administrator_not_found_handler(
        request: Request,
        exc: AdministratorNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"message": str(exc), "administrator_id": exc.administrator_id}
    )
