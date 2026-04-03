from __future__ import annotations

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from starlette.requests import Request

from app.services.errors import BadRequestError, ForbiddenError, NotFoundError, ServiceError, ValidationError


def _json_detail(detail: str, status_code: int) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": detail})


async def service_error_handler(_: Request, exc: ServiceError) -> JSONResponse:
    if isinstance(exc, NotFoundError):
        return _json_detail(exc.detail, status.HTTP_404_NOT_FOUND)
    if isinstance(exc, ValidationError):
        return _json_detail(exc.detail, status.HTTP_422_UNPROCESSABLE_ENTITY)
    if isinstance(exc, ForbiddenError):
        return _json_detail(exc.detail, status.HTTP_403_FORBIDDEN)
    if isinstance(exc, BadRequestError):
        return _json_detail(exc.detail, status.HTTP_400_BAD_REQUEST)
    return _json_detail(exc.detail, status.HTTP_500_INTERNAL_SERVER_ERROR)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ServiceError, service_error_handler)
