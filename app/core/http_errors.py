from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from app.core.exceptions.repository import (
    RepositoryException,
    ConnectionFailure,
    TransactionFailure,
    UniqueConstraintFailure,
)
from app.core.exceptions.domain import DomainException
from fastapi.responses import JSONResponse
from fastapi import status


def register_exception_handlers(app: FastAPI):
    """
    Register exception handlers for the application
    
    Note: FastAPI checks handlers in reverse order of registration.
    Register more specific handlers first, then generic ones.

    Args:
        app: FastAPI
    """

    # Register generic Exception handler first (checked last by FastAPI)
    @app.exception_handler(Exception)
    async def handle_generic_exception(request: Request, exc: Exception):
        """
        Handle any other unexpected exceptions

        Args:
            request: Request
            exc: Exception
        """
        import logging
        logger = logging.getLogger(__name__)
        logger.exception("Unexpected error occurred")
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "message": "An unexpected error occurred while processing your request. Please try again later or contact support.",
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "details": str(exc) if str(exc) else None
                }
            }
        )

    # Register DomainException handler (checked before generic Exception)
    @app.exception_handler(DomainException)
    async def handle_domain_exception(request: Request, exc: DomainException):
        """
        Handle domain exceptions (business logic errors)

        Args:
            request: Request
            exc: DomainException
        """
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status": "error",
                "message": exc.message,
                "error": {
                    "code": exc.error_code,
                    "details": exc.message
                }
            }
        )

    # Register RepositoryException handler (checked before generic Exception)
    @app.exception_handler(RepositoryException)
    async def handle_repository_exception(request: Request, exc: RepositoryException):
        """
        Handle repository exceptions

        Args:
            request: Request
            exc: RepositoryException
        """
        if isinstance(exc, ConnectionFailure):
            message = (
                "Unable to establish a connection to the database. "
                "This may be due to network issues, database server being unavailable, "
                "or incorrect connection configuration. Please try again later or contact support."
            )
            error_code = "DATABASE_CONNECTION_FAILURE"
        elif isinstance(exc, TransactionFailure):
            message = (
                "A database transaction failed to complete. "
                "This may occur due to data conflicts, constraint violations, or system errors. "
                "Your changes have been rolled back. Please verify your data and try again."
            )
            error_code = "DATABASE_TRANSACTION_FAILURE"
        elif isinstance(exc, UniqueConstraintFailure):
            message = (
                "The operation failed because it would create a duplicate entry. "
                "Please ensure all unique fields contain unique values. "
                "If you believe this is an error, please contact support."
            )
            error_code = "DATABASE_UNIQUE_CONSTRAINT_FAILURE"
        else:
            message = (
                "An unexpected error occurred while processing your request. "
                "Our team has been notified and is working to resolve the issue. "
                "Please try again later or contact support if the problem persists."
            )
            error_code = "INTERNAL_SERVER_ERROR"

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "message": message,
                "error": {
                    "code": error_code,
                    "details": str(exc) if str(exc) else None
                }
            }
        )

    # Register RequestValidationError handler last (checked first by FastAPI)
    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        """
        Handle request validation errors (Pydantic validation errors)

        Args:
            request: Request
            exc: RequestValidationError
        """
        # Extract error messages from validation errors
        errors: list[dict[str, str]] = []
        for error in exc.errors():
            location = error.get("loc", [])
            # First element is the source (body, query, path, header)
            source = str(location[0]) if len(location) > 0 else "unknown"
            # Remaining elements form the field path
            field_path = " -> ".join(str(loc) for loc in location[1:]) if len(location) > 1 else str(location[0]) if len(location) == 1 else "unknown"
            error_type = error.get("type", "validation_error")
            error_msg = error.get("msg", "Validation error")
            
            errors.append({
                "field": field_path,
                "source": source,
                "type": error_type,
                "message": error_msg
            })
        
        # Create user-friendly message
        if len(errors) == 1:
            message = f"Validation error: {errors[0]['message']}"
        else:
            message = f"Validation failed for {len(errors)} field(s). Please check your input."
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "status": "error",
                "message": message,
                "error": errors
            }
        )
