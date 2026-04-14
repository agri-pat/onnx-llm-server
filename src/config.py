"""Configuration management using pydantic-settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ServerSettings(BaseSettings):
    """Server configuration."""

    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1
    timeout_seconds: int = 30


class InferenceSettings(BaseSettings):
    """Inference configuration."""

    default_model: str | None = None
    max_tokens: int = 512
    temperature: float = 0.7
    top_p: float = 0.9
    max_batch_size: int = 8
    batch_timeout_ms: int = 50


class LimitsSettings(BaseSettings):
    """Limits configuration."""

    max_request_tokens: int = 2048
    max_concurrent_requests: int = 100
    request_timeout_seconds: int = 60


class LoggingSettings(BaseSettings):
    """Logging configuration."""

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    format: Literal["json", "console"] = "json"
    access_log: bool = True


class MetricsSettings(BaseSettings):
    """Metrics configuration."""

    enabled: bool = True
    path: str = "/metrics"


class HealthSettings(BaseSettings):
    """Health check configuration."""

    path: str = "/health"


class Settings(BaseSettings):
    """Application settings loaded from environment and config files."""

    model_config = SettingsConfigDict(
        env_prefix="ONNX_LLM_",
        env_nested_delimiter="__",
        case_sensitive=False,
    )

    # Server settings
    server: ServerSettings = Field(default_factory=ServerSettings)

    # Inference settings
    inference: InferenceSettings = Field(default_factory=InferenceSettings)

    # Limits
    limits: LimitsSettings = Field(default_factory=LimitsSettings)

    # Logging
    logging: LoggingSettings = Field(default_factory=LoggingSettings)

    # Metrics
    metrics: MetricsSettings = Field(default_factory=MetricsSettings)

    # Health
    health: HealthSettings = Field(default_factory=HealthSettings)

    # Model settings
    registry_path: str = "config/models.yaml"
    models_dir: str = "models"
    auto_load_default: bool = True

    @property
    def default_model(self) -> str | None:
        """Get default model name."""
        return self.inference.default_model

    @property
    def max_tokens(self) -> int:
        """Get max tokens for generation."""
        return self.inference.max_tokens

    @property
    def temperature(self) -> float:
        """Get default temperature."""
        return self.inference.temperature

    @property
    def top_p(self) -> float:
        """Get default top_p."""
        return self.inference.top_p


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    config_path = Path("config/default.yaml")
    if config_path.exists():
        with open(config_path) as f:
            config_data = yaml.safe_load(f)
        return Settings(**config_data)
    return Settings()


# Global settings instance
settings = get_settings()
