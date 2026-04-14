"""Structured request logging middleware."""

import time
from typing import Callable

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = structlog.get_logger()


class RequestLoggerMiddleware(BaseHTTPMiddleware):
    """Middleware for logging HTTP requests."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and log details."""
        start_time = time.perf_counter()

        # Log request
        log = logger.bind(
            method=request.method,
            path=request.url.path,
            query=str(request.query_params),
            client=request.client.host if request.client else None,
        )

        log.info("request_started")

        try:
            response = await call_next(request)

            # Calculate latency
            latency_ms = (time.perf_counter() - start_time) * 1000

            # Log response
            log.info(
                "request_completed",
                status_code=response.status_code,
                latency_ms=round(latency_ms, 2),
            )

            # Add latency header
            response.headers["X-Process-Time-Ms"] = f"{latency_ms:.2f}"

            return response

        except Exception as exc:
            latency_ms = (time.perf_counter() - start_time) * 1000

            log.error(
                "request_failed",
                error=str(exc),
                error_type=type(exc).__name__,
                latency_ms=round(latency_ms, 2),
            )
            raise


def setup_logging(level: str = "INFO", log_format: str = "json") -> None:
    """Configure structured logging."""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.dev.set_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer() if log_format == "json" else structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(structlog.stdlib, level, structlog.stdlib.INFO)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
