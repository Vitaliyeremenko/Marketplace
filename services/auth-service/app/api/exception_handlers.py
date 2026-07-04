from fastapi import Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import (
    InvalidBearerTokenError,
    InvalidPasswordError,
    MissingAuthorizationHeaderError,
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
