"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import generate, health, metrics, models
from src.config import settings
from src.middleware.error_handler import add_error_handlers
from src.middleware.request_logger import RequestLoggerMiddleware
from src.models.manager import ModelManager
from src.observability.metrics import setup_metrics


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    model_manager = ModelManager()
    app.state.model_manager = model_manager

    # Load default model if configured
    if settings.auto_load_default and settings.default_model:
        await model_manager.load(settings.default_model)

    setup_metrics()

    yield

    # Shutdown
    await model_manager.unload_all()


app = FastAPI(
    title="ONNX LLM Inference Server",
    description="FastAPI-based LLM inference server with ONNX Runtime backend",
    version="0.1.0",
    lifespan=lifespan,
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLoggerMiddleware)
add_error_handlers(app)

# Routes
app.include_router(generate.router, prefix="/generate", tags=["generation"])
app.include_router(models.router, prefix="/models", tags=["models"])
app.include_router(health.router, tags=["health"])
app.include_router(metrics.router, tags=["metrics"])


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "ONNX LLM Inference Server",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics",
    }
