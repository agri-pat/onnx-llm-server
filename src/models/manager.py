"""Model lifecycle management."""

import asyncio
from typing import Any

from src.config import settings
from src.inference.engine import InferenceEngine
from src.middleware.error_handler import ModelLoadError, ModelNotFoundError
from src.models.loader import load_model, unload_model
from src.models.registry import ModelConfig, ModelRegistry
from src.observability.health import HealthStatus, health_checker


class ModelManager:
    """Manages model lifecycle and provides access to inference engines."""

    def __init__(self, registry_path: str | None = None):
        self._registry = ModelRegistry(registry_path or settings.registry_path)
        self._engines: dict[str, InferenceEngine] = {}
        self._default_model: str | None = None
        self._loading: set[str] = set()

        # Register health component
        health_checker.update(
            "model_manager",
            HealthStatus.HEALTHY,
            "Initialized",
        )

    async def load(self, model_name: str, **kwargs) -> InferenceEngine:
        """Load a model by name."""
        if model_name in self._loading:
            raise ModelLoadError(model_name, "Model is already loading")

        if model_name in self._engines:
            return self._engines[model_name]

        # Get model config
        config = self._registry.get(model_name)
        if not config:
            raise ModelNotFoundError(model_name)

        self._loading.add(model_name)

        try:
            engine = await load_model(
                model_path=config.path,
                tokenizer_path=config.tokenizer,
                **kwargs,
            )

            self._engines[model_name] = engine

            # Set as default if first model
            if not self._default_model:
                self._default_model = model_name

            # Update health
            health_checker.update(
                "model_manager",
                HealthStatus.HEALTHY,
                f"Model '{model_name}' loaded",
                {"loaded_models": list(self._engines.keys())},
            )

            return engine

        finally:
            self._loading.discard(model_name)

    async def unload(self, model_name: str) -> None:
        """Unload a model by name."""
        if model_name not in self._engines:
            raise ModelNotFoundError(model_name)

        engine = self._engines[model_name]
        await unload_model(engine, model_name)

        del self._engines[model_name]

        # Update default if needed
        if self._default_model == model_name:
            self._default_model = next(iter(self._engines), None)

        # Update health
        status = HealthStatus.HEALTHY if self._engines else HealthStatus.DEGRADED
        health_checker.update(
            "model_manager",
            status,
            f"Model '{model_name}' unloaded",
            {"loaded_models": list(self._engines.keys())},
        )

    async def unload_all(self) -> None:
        """Unload all loaded models."""
        tasks = [self.unload(name) for name in list(self._engines.keys())]
        await asyncio.gather(*tasks, return_exceptions=True)

    def get(self, model_name: str) -> InferenceEngine | None:
        """Get a loaded engine by name."""
        return self._engines.get(model_name)

    def get_default(self) -> InferenceEngine | None:
        """Get the default engine."""
        if self._default_model:
            return self._engines.get(self._default_model)
        return None

    def get_default_name(self) -> str | None:
        """Get the default model name."""
        return self._default_model

    def list_loaded(self) -> list[str]:
        """List loaded model names."""
        return list(self._engines.keys())

    def list_available(self) -> list[ModelConfig]:
        """List available models from registry."""
        return self._registry.list()

    def is_loaded(self, model_name: str) -> bool:
        """Check if a model is loaded."""
        return model_name in self._engines

    def get_status(self) -> dict[str, Any]:
        """Get manager status."""
        return {
            "loaded_models": self.list_loaded(),
            "available_models": [m.name for m in self.list_available()],
            "default_model": self._default_model,
            "currently_loading": list(self._loading),
        }
