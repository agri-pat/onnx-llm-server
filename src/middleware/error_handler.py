"""Global error handling middleware."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError


class InferenceError(Exception):
    """Error during inference."""

    def __init__(self, message: str, details: dict | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ModelNotFoundError(Exception):
    """Model not found error."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        super().__init__(f"Model '{model_name}' not found")


class ModelLoadError(Exception):
    """Error loading model."""

    def __init__(self, model_name: str, reason: str):
        self.model_name = model_name
        self.reason = reason
        super().__init__(f"Failed to load model '{model_name}': {reason}")


class ResourceExhaustedError(Exception):
    """Resource exhausted error."""

    def __init__(self, resource: str, limit: str):
        self.resource = resource
        self.limit = limit
        super().__init__(f"{resource} exhausted (limit: {limit})")


class InvalidRequestError(Exception):
    """Invalid request error."""

    def __init__(self, message: str, field: str | None = None):
        self.message = message
        self.field = field
        super().__init__(self.message)


def add_error_handlers(app: FastAPI) -> None:
    """Add global error handlers to the FastAPI app."""

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle validation errors."""
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            })
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "validation_error",
                "message": "Request validation failed",
                "details": errors,
            },
        )

    @app.exception_handler(InferenceError)
    async def inference_error_handler(request: Request, exc: InferenceError):
        """Handle inference errors."""
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "inference_error",
                "message": exc.message,
                "details": exc.details,
            },
        )

    @app.exception_handler(ModelNotFoundError)
    async def model_not_found_handler(request: Request, exc: ModelNotFoundError):
        """Handle model not found errors."""
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "model_not_found",
                "message": f"Model '{exc.model_name}' not found",
            },
        )

    @app.exception_handler(ModelLoadError)
    async def model_load_error_handler(request: Request, exc: ModelLoadError):
        """Handle model load errors."""
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "model_load_error",
                "message": f"Failed to load model '{exc.model_name}'",
                "reason": exc.reason,
            },
        )

    @app.exception_handler(ResourceExhaustedError)
    async def resource_exhausted_handler(request: Request, exc: ResourceExhaustedError):
        """Handle resource exhausted errors."""
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "error": "resource_exhausted",
                "message": f"{exc.resource} exhausted",
                "limit": exc.limit,
            },
        )

    @app.exception_handler(InvalidRequestError)
    async def invalid_request_handler(request: Request, exc: InvalidRequestError):
        """Handle invalid request errors."""
        content = {
            "error": "invalid_request",
            "message": exc.message,
        }
        if exc.field:
            content["field"] = exc.field
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=content,
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle all other exceptions."""
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "internal_error",
                "message": "An unexpected error occurred",
            },
        )
