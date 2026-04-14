"""Unit tests for InferenceEngine."""

import pytest

from src.inference.engine import GenerationConfig, GenerationResult


def test_generation_config_defaults():
    """Test default values for GenerationConfig."""
    config = GenerationConfig()

    assert config.max_tokens == 100
    assert config.temperature == 0.7
    assert config.top_p == 0.9
    assert config.top_k == 50
    assert config.stop_sequences is None
    assert config.repetition_penalty == 1.0


def test_generation_config_custom():
    """Test custom values for GenerationConfig."""
    config = GenerationConfig(
        max_tokens=200,
        temperature=0.5,
        top_p=0.8,
        stop_sequences=["<|endoftext|>", "\n\n"],
    )

    assert config.max_tokens == 200
    assert config.temperature == 0.5
    assert config.top_p == 0.8
    assert config.stop_sequences == ["<|endoftext|>", "\n\n"]


def test_generation_result():
    """Test GenerationResult dataclass."""
    result = GenerationResult(
        text="Hello, world!",
        tokens=10,
        prompt_tokens=5,
        finish_reason="stop",
        latency_ms=123.45,
    )

    assert result.text == "Hello, world!"
    assert result.tokens == 10
    assert result.prompt_tokens == 5
    assert result.finish_reason == "stop"
    assert result.latency_ms == 123.45


@pytest.mark.asyncio
async def test_onnx_backend_not_loaded():
    """Test ONNXBackend when no model is loaded."""
    from src.inference.onnx_backend import ONNXBackend

    backend = ONNXBackend()

    assert not backend.is_loaded()
    assert backend.get_model_info() == {}

    config = GenerationConfig(max_tokens=10)
    with pytest.raises(RuntimeError, match="No model loaded"):
        await backend.generate("test", config)
