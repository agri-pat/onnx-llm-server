"""Model registry for managing available models."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class ModelConfig:
    """Configuration for a model."""

    name: str
    path: str
    tokenizer: str | None = None
    max_length: int = 2048
    description: str = ""
    enabled: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


class ModelRegistry:
    """Registry for available models."""

    def __init__(self, registry_path: str = "config/models.yaml"):
        self._registry_path = Path(registry_path)
        self._models: dict[str, ModelConfig] = {}
        self._load_registry()

    def _load_registry(self) -> None:
        """Load model registry from YAML file."""
        if not self._registry_path.exists():
            return

        with open(self._registry_path) as f:
            data = yaml.safe_load(f)

        if not data or "models" not in data:
            return

        for name, config in data["models"].items():
            if config.get("enabled", True):
                self._models[name] = ModelConfig(
                    name=name,
                    path=config.get("path", ""),
                    tokenizer=config.get("tokenizer"),
                    max_length=config.get("max_length", 2048),
                    description=config.get("description", ""),
                    enabled=config.get("enabled", True),
                    metadata=config.get("metadata", {}),
                )

    def get(self, name: str) -> ModelConfig | None:
        """Get a model configuration by name."""
        return self._models.get(name)

    def list(self) -> list[ModelConfig]:
        """List all available models."""
        return list(self._models.values())

    def exists(self, name: str) -> bool:
        """Check if a model exists in the registry."""
        return name in self._models

    def get_default(self) -> ModelConfig | None:
        """Get the default model (first enabled model)."""
        for model in self._models.values():
            if model.enabled:
                return model
        return None

    def reload(self) -> None:
        """Reload the registry from disk."""
        self._models.clear()
        self._load_registry()
