"""API routes module."""

from fastapi import APIRouter

from src.api.routes import generate, health, metrics, models

# Re-export routers
__all__ = ["generate", "health", "metrics", "models"]
