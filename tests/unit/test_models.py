"""Unit tests for model management."""

import pytest

from src.models.registry import ModelConfig, ModelRegistry


def test_model_config_defaults():
    """Test ModelConfig default values."""
    config = ModelConfig(
        name="test-model",
        path="/path/to/model.onnx",
    )

    assert config.name == "test-model"
    assert config.path == "/path/to/model.onnx"
    assert config.tokenizer is None
    assert config.max_length == 2048
    assert config.description == ""
    assert config.enabled is True


def test_model_registry_empty():
    """Test ModelRegistry with no registry file."""
    registry = ModelRegistry("nonexistent.yaml")

    assert registry.list() == []
    assert registry.get("any-model") is None
    assert registry.get_default() is None


def test_model_registry_get_default():
    """Test getting default model from registry."""
    # Create in-memory registry
    registry = ModelRegistry("nonexistent.yaml")
    registry._models = {
        "model-a": ModelConfig(name="model-a", path="/a.onnx", enabled=True),
        "model-b": ModelConfig(name="model-b", path="/b.onnx", enabled=False),
    }

    default = registry.get_default()
    assert default is not None
    assert default.name == "model-a"


def test_model_registry_exists():
    """Test checking if model exists."""
    registry = ModelRegistry("nonexistent.yaml")
    registry._models = {
        "model-a": ModelConfig(name="model-a", path="/a.onnx"),
    }

    assert registry.exists("model-a") is True
    assert registry.exists("model-b") is False
