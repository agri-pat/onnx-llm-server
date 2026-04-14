"""API request dependencies."""

from fastapi import Depends, Request
from typing import Annotated

from src.inference.engine import InferenceEngine
from src.middleware.error_handler import ModelNotFoundError
from src.models.manager import ModelManager


def get_model_manager(request: Request) -> ModelManager:
    """Get the model manager from app state."""
    return request.app.state.model_manager


def get_engine(
    model_name: str | None,
    manager: Annotated[ModelManager, Depends(get_model_manager)],
) -> InferenceEngine:
    """Get an inference engine for the specified model."""
    if model_name:
        engine = manager.get(model_name)
        if not engine:
            raise ModelNotFoundError(model_name)
        return engine

    # Use default model
    engine = manager.get_default()
    if not engine:
        raise ModelNotFoundError("default")
    return engine


# Type aliases for dependency injection
ModelManagerDep = Annotated[ModelManager, Depends(get_model_manager)]
