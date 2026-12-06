from typing import Any

from fastapi import HTTPException, status


class AppError(HTTPException):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(
            status_code=status_code,
            detail={"code": code, "message": message, "details": details or {}},
            headers=headers,
        )
        self.code = code
        self.message = message
        self.details = details or {}


class BadRequestError(AppError):
    def __init__(self, message: str, code: str = "bad_request", details: dict | None = None) -> None:
        super().__init__(status.HTTP_400_BAD_REQUEST, code, message, details)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Authentication required", code: str = "unauthorized") -> None:
        super().__init__(status.HTTP_401_UNAUTHORIZED, code, message)


class ForbiddenError(AppError):
    def __init__(self, message: str = "You do not have permission", code: str = "forbidden") -> None:
        super().__init__(status.HTTP_403_FORBIDDEN, code, message)


class NotFoundError(AppError):
    def __init__(self, message: str = "Resource not found", code: str = "not_found") -> None:
        super().__init__(status.HTTP_404_NOT_FOUND, code, message)


class ConflictError(AppError):
    def __init__(self, message: str, code: str = "conflict", details: dict | None = None) -> None:
        super().__init__(status.HTTP_409_CONFLICT, code, message, details)


class ValidationAppError(AppError):
    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(status.HTTP_422_UNPROCESSABLE_ENTITY, "validation_error", message, details)


class RateLimitError(AppError):
    def __init__(self, message: str = "Too many requests", retry_after: int = 60) -> None:
        retry_after = max(1, int(retry_after))
        super().__init__(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "rate_limited",
            message,
            {"retry_after": retry_after},
            {"Retry-After": str(retry_after)},
        )


class PaymentError(AppError):
    def __init__(self, message: str, code: str = "payment_error") -> None:
        super().__init__(status.HTTP_502_BAD_GATEWAY, code, message)


class ServiceUnavailableError(AppError):
    def __init__(self, message: str = "Service temporarily unavailable", code: str = "unavailable") -> None:
        super().__init__(status.HTTP_503_SERVICE_UNAVAILABLE, code, message)


class GoneError(AppError):
    def __init__(self, message: str, code: str = "gone") -> None:
        super().__init__(status.HTTP_410_GONE, code, message)
