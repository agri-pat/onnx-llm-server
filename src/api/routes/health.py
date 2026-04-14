"""Health check endpoint."""

from fastapi import APIRouter, Response

from src.observability.health import HealthStatus, health_checker
from src.observability.metrics import record_request

router = APIRouter()


@router.get("/health")
async def health_check(response: Response) -> dict:
    """Check server health status."""
    status, details = health_checker.get_status()

    # Set response status code
    if status == HealthStatus.UNHEALTHY:
        response.status_code = 503
    elif status == HealthStatus.DEGRADED:
        response.status_code = 200  # Still operational

    record_request("GET", "/health", response.status_code)

    return details


@router.get("/health/ready")
async def readiness_check(response: Response) -> dict:
    """Check if server is ready to accept requests."""
    status, details = health_checker.get_status()

    # Check if at least one model is loaded
    model_manager_health = details.get("components", {}).get("model_manager", {})
    loaded_models = model_manager_health.get("loaded_models", [])

    if not loaded_models:
        response.status_code = 503
        return {
            "ready": False,
            "reason": "No models loaded",
        }

    record_request("GET", "/health/ready", 200)

    return {
        "ready": True,
        "models": loaded_models,
    }


@router.get("/health/live")
async def liveness_check() -> dict:
    """Check if server is alive (always returns 200 if process is running)."""
    record_request("GET", "/health/live", 200)
    return {"alive": True}
