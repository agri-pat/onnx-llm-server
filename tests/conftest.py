"""Pytest configuration and fixtures."""

import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient

from src.main import app
from src.models.manager import ModelManager


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_client() -> TestClient:
    """Create a test client."""
    return TestClient(app)


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def model_manager() -> ModelManager:
    """Create a model manager instance."""
    return ModelManager()


@pytest.fixture
def sample_prompt() -> str:
    """Sample prompt for testing."""
    return "The quick brown fox jumps over the"


@pytest.fixture
def sample_config() -> dict:
    """Sample generation config for testing."""
    return {
        "max_tokens": 50,
        "temperature": 0.7,
        "top_p": 0.9,
    }
