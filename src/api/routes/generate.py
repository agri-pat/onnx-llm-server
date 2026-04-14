"""Generation endpoints."""

import time
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from src.api.dependencies import ModelManagerDep
from src.config import settings
from src.inference.engine import GenerationConfig
from src.middleware.error_handler import InvalidRequestError
from src.observability.metrics import record_inference, record_request

router = APIRouter()


class GenerateRequest(BaseModel):
    """Request model for text generation."""

    prompt: str = Field(..., min_length=1, max_length=10000, description="The input prompt")
    model: str | None = Field(None, description="Model name (uses default if not specified)")
    max_tokens: int = Field(default=100, ge=1, le=2048, description="Maximum tokens to generate")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    top_p: float = Field(default=0.9, ge=0.0, le=1.0, description="Top-p sampling")
    stop: list[str] | None = Field(None, description="Stop sequences")


class GenerateResponse(BaseModel):
    """Response model for text generation."""

    text: str
    tokens: int
    prompt_tokens: int
    latency_ms: float
    model: str
    finish_reason: str


class BatchGenerateRequest(BaseModel):
    """Request model for batch generation."""

    prompts: list[str] = Field(..., min_length=1, max_length=32, description="List of prompts")
    model: str | None = Field(None, description="Model name")
    max_tokens: int = Field(default=100, ge=1, le=2048)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    top_p: float = Field(default=0.9, ge=0.0, le=1.0)
    stop: list[str] | None = Field(None)


class BatchGenerateResponse(BaseModel):
    """Response model for batch generation."""

    results: list[GenerateResponse]
    total_latency_ms: float


@router.post("", response_model=GenerateResponse)
async def generate(
    request: Request,
    body: GenerateRequest,
    manager: ModelManagerDep,
) -> GenerateResponse:
    """Generate text completion for a single prompt."""
    start_time = time.perf_counter()

    # Validate prompt length
    if len(body.prompt) > settings.limits.max_request_tokens * 4:  # Rough char estimate
        raise InvalidRequestError(
            f"Prompt too long (max {settings.limits.max_request_tokens} tokens)",
            field="prompt",
        )

    # Get engine
    model_name = body.model or manager.get_default_name()
    if not model_name:
        raise InvalidRequestError("No model loaded and no model specified", field="model")

    engine = manager.get(model_name)
    if not engine:
        raise InvalidRequestError(f"Model '{model_name}' not loaded", field="model")

    # Create config
    config = GenerationConfig(
        max_tokens=min(body.max_tokens, settings.limits.max_request_tokens),
        temperature=body.temperature,
        top_p=body.top_p,
        stop_sequences=body.stop,
    )

    # Generate
    result = await engine.generate(body.prompt, config)

    # Record metrics
    latency_seconds = time.perf_counter() - start_time
    record_inference(model_name, latency_seconds, result.tokens)
    record_request("POST", "/generate", 200)

    return GenerateResponse(
        text=result.text,
        tokens=result.tokens,
        prompt_tokens=result.prompt_tokens,
        latency_ms=result.latency_ms,
        model=model_name,
        finish_reason=result.finish_reason,
    )


@router.post("/batch", response_model=BatchGenerateResponse)
async def generate_batch(
    request: Request,
    body: BatchGenerateRequest,
    manager: ModelManagerDep,
) -> BatchGenerateResponse:
    """Generate text completions for multiple prompts."""
    start_time = time.perf_counter()

    model_name = body.model or manager.get_default_name()
    if not model_name:
        raise InvalidRequestError("No model loaded and no model specified", field="model")

    engine = manager.get(model_name)
    if not engine:
        raise InvalidRequestError(f"Model '{model_name}' not loaded", field="model")

    config = GenerationConfig(
        max_tokens=min(body.max_tokens, settings.limits.max_request_tokens),
        temperature=body.temperature,
        top_p=body.top_p,
        stop_sequences=body.stop,
    )

    # Generate batch
    results = await engine.generate_batch(body.prompts, config)

    total_latency_ms = (time.perf_counter() - start_time) * 1000

    response_results = [
        GenerateResponse(
            text=r.text,
            tokens=r.tokens,
            prompt_tokens=r.prompt_tokens,
            latency_ms=r.latency_ms,
            model=model_name,
            finish_reason=r.finish_reason,
        )
        for r in results
    ]

    record_request("POST", "/generate/batch", 200)

    return BatchGenerateResponse(
        results=response_results,
        total_latency_ms=total_latency_ms,
    )


@router.get("/stream")
async def generate_stream(
    request: Request,
    prompt: str,
    model: str | None = None,
    max_tokens: int = 100,
    temperature: float = 0.7,
    top_p: float = 0.9,
    manager: ModelManagerDep = Depends(lambda: request.app.state.model_manager),
):
    """Generate text as a stream of tokens (Server-Sent Events)."""
    from src.inference.engine import GenerationConfig

    model_name = model or manager.get_default_name()
    if not model_name:
        raise InvalidRequestError("No model loaded and no model specified")

    engine = manager.get(model_name)
    if not engine:
        raise InvalidRequestError(f"Model '{model_name}' not loaded")

    config = GenerationConfig(
        max_tokens=min(max_tokens, settings.limits.max_request_tokens),
        temperature=temperature,
        top_p=top_p,
    )

    async def event_generator():
        """Generate SSE events."""
        import json

        yield f"data: {json.dumps({'event': 'start', 'model': model_name})}\n\n"

        token_count = 0
        async for token in engine.generate_stream(prompt, config):
            token_count += 1
            yield f"data: {json.dumps({'event': 'token', 'text': token})}\n\n"

        yield f"data: {json.dumps({'event': 'done', 'tokens': token_count})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
