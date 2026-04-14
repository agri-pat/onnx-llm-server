"""Model management endpoints."""

from typing import Any

from fastapi import APIRouter, HTTPException

from src.api.dependencies import ModelManagerDep
from src.middleware.error_handler import ModelNotFoundError
from src.observability.metrics import record_request

router = APIRouter()


class ModelInfo(BaseModel):
    """Model information response."""

    name: str
    path: str
    loaded: bool
    description: str = ""
    max_length: int = 2048


class ModelStatus(BaseModel):
    """Overall model status."""

    loaded_models: list[str]
    available_models: list[str]
    default_model: str | None


class LoadRequest(BaseModel):
    """Request to load a model."""

    model: str
    set_default: bool = False


class UnloadRequest(BaseModel):
    """Request to unload a model."""

    model: str


from pydantic import BaseModel


@router.get("", response_model=dict[str, Any])
async def list_models(manager: ModelManagerDep) -> dict[str, Any]:
    """List all models with their status."""
    loaded = set(manager.list_loaded())
    available = manager.list_available()

    models = []
    for config in available:
        models.append({
            "name": config.name,
            "path": config.path,
            "loaded": config.name in loaded,
            "description": config.description,
            "max_length": config.max_length,
        })

    record_request("GET", "/models", 200)

    return {
        "models": models,
        "default_model": manager.get_default_name(),
    }


@router.post("/load")
async def load_model(
    request: LoadRequest,
    manager: ModelManagerDep,
) -> dict[str, Any]:
    """Load a model by name."""
    try:
        await manager.load(request.model)

        if request.set_default:
            # Manager already sets first loaded as default
            pass

        record_request("POST", "/models/load", 200)

        return {
            "status": "loaded",
            "model": request.model,
            "is_default": manager.get_default_name() == request.model,
        }
    except ModelNotFoundError:
        raise HTTPException(status_code=404, detail=f"Model '{request.model}' not found in registry")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load model: {str(e)}")


@router.post("/unload")
async def unload_model(
    request: UnloadRequest,
    manager: ModelManagerDep,
) -> dict[str, Any]:
    """Unload a model by name."""
    if not manager.is_loaded(request.model):
        raise HTTPException(status_code=400, detail=f"Model '{request.model}' is not loaded")

    try:
        await manager.unload(request.model)

        record_request("POST", "/models/unload", 200)

        return {
            "status": "unloaded",
            "model": request.model,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to unload model: {str(e)}")


@router.get("/status")
async def get_status(manager: ModelManagerDep) -> dict[str, Any]:
    """Get model manager status."""
    return manager.get_status()
