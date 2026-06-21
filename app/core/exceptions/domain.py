class DomainException(Exception):
    """Base class for business-rule exceptions."""

    def __init__(self, message: str, error_code: str, status_code: int = 400):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(DomainException):
    """Raised when a resource does not exist."""

    def __init__(
        self,
        resource_type: str,
        resource_id: int | str | None = None,
        message: str | None = None,
    ):
        if message is None:
            message = (
                f"{resource_type} with id {resource_id} not found"
                if resource_id is not None
                else f"{resource_type} not found"
            )
        super().__init__(
            message=message,
            error_code="NOT_FOUND",
            status_code=404,
        )


class DuplicateError(DomainException):
    """Raised when unique business data already exists."""

    def __init__(self, message: str, resource_type: str | None = None):
        super().__init__(
            message=message,
            error_code=f"DUPLICATE_{resource_type.upper()}" if resource_type else "DUPLICATE",
            status_code=400,
        )


class ValidationError(DomainException):
    """Raised when business validation fails."""

    def __init__(
        self,
        message: str,
        error_code: str = "VALIDATION_ERROR",
        status_code: int = 400,
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status_code,
        )
