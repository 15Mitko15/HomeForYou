"""Errors"""

from fastapi import HTTPException


class AppException(HTTPException):
    """An default app exception"""

    def __init__(
        self, status_code: int, message: str, headers: dict[str, str] | None = None
    ):
        super().__init__(status_code=status_code, detail=message, headers=headers)


class BadError(AppException):
    """Exception raised for a 400 code."""

    def __init__(self, message: str = "Bad request"):
        super().__init__(400, message)


class UnauthorizedError(AppException):
    """Exception raised for a 401 code."""

    def __init__(self, message: str = "Unauthorized"):
        super().__init__(401, message, headers={"WWW-Authenticate": "Bearer"})


class ForbiddenError(AppException):
    """Exception raised for 403 code."""

    def __init__(self, message: str = "Forbidden"):
        super().__init__(403, message)


class NotFoundError(AppException):
    """Exception raised for a 404 code."""

    def __init__(self, message: str = "Not found"):
        super().__init__(404, message)


class ConflictError(AppException):
    """Exception raised for a 409 code."""

    def __init__(self, message: str = "Conflict"):
        super().__init__(409, message)


class UnprocessableError(AppException):
    """Exception raised for a 422 code."""

    def __init__(self, message: str = "Unprocessable request"):
        super().__init__(422, message)


class UniqueEmailError(ConflictError):
    """Exception raised when a user tries to register with an email that already exists."""

    def __init__(self, message: str = "Email already exists."):
        super().__init__(message)


class UniqueUsernameError(ConflictError):
    """Exception raised when a user tries to register with a username that already exists."""

    def __init__(self, message: str = "Username already exists."):
        super().__init__(message)


class PropertyNotFoundError(NotFoundError):
    """Exception raised when a property does not exist."""

    def __init__(self, property_id: int):
        super().__init__(f"Property with id {property_id} not found")


class UnknownNeighborhoodError(UnprocessableError):
    """Exception raised when a property points to a neighborhood that does not exist."""

    def __init__(self, message: str = "Neighborhood does not exist."):
        super().__init__(message)
