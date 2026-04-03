from __future__ import annotations


class ServiceError(Exception):
    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class NotFoundError(ServiceError):
    pass


class BadRequestError(ServiceError):
    pass


class ValidationError(ServiceError):
    pass


class ForbiddenError(ServiceError):
    pass
