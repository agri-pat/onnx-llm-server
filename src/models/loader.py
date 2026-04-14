"""Model loading logic."""

import asyncio
import time
from pathlib import Path
from typing import Any

from src.inference.engine import InferenceEngine
from src.inference.onnx_backend import ONNXBackend
from src.inference.tokenizer import Tokenizer
from src.middleware.error_handler import ModelLoadError
from src.observability.metrics import record_model_load, set_model_loaded


async def load_model(
    model_path: str,
    tokenizer_path: str | None = None,
    engine_type: str = "onnx",
    **kwargs,
) -> InferenceEngine:
    """Load a model and return the inference engine."""
    start_time = time.perf_counter()

    # Check model file exists
    path = Path(model_path)
    if not path.exists():
        raise ModelLoadError(model_path, "Model file not found")

    # Create engine based on type
    if engine_type == "onnx":
        engine = ONNXBackend()
    else:
        raise ModelLoadError(model_path, f"Unsupported engine type: {engine_type}")

    try:
        # Load model
        await engine.load(model_path, **kwargs)

        # Load tokenizer if provided
        if tokenizer_path:
            tokenizer = Tokenizer(tokenizer_path)
            engine._tokenizer = tokenizer

        # Record metrics
        load_time = time.perf_counter() - start_time
        record_model_load(model_path, load_time)
        set_model_loaded(model_path, True)

        return engine

    except Exception as e:
        raise ModelLoadError(model_path, str(e))


async def unload_model(engine: InferenceEngine, model_name: str) -> None:
    """Unload a model and clean up resources."""
    await engine.unload()
    set_model_loaded(model_name, False)


def get_model_info(model_path: str, engine: InferenceEngine) -> dict[str, Any]:
    """Get information about a loaded model."""
    path = Path(model_path)
    engine_info = engine.get_model_info()

    return {
        "path": str(path),
        "name": path.stem,
        "size_mb": path.stat().st_size / (1024 * 1024) if path.exists() else 0,
        **engine_info,
    }
