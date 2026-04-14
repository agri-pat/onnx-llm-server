"""Integration tests for model management endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_list_models(test_client: TestClient):
    """Test listing available models."""
    response = test_client.get("/models")

    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert isinstance(data["models"], list)


def test_load_model_not_found(test_client: TestClient):
    """Test loading a model that doesn't exist."""
    response = test_client.post(
        "/models/load",
        json={"model": "nonexistent-model"},
    )

    assert response.status_code in [404, 500]


def test_unload_model_not_loaded(test_client: TestClient):
    """Test unloading a model that isn't loaded."""
    response = test_client.post(
        "/models/unload",
        json={"model": "some-model"},
    )

    assert response.status_code == 400


def test_model_status(test_client: TestClient):
    """Test getting model manager status."""
    response = test_client.get("/models/status")

    assert response.status_code == 200
    data = response.json()
    assert "loaded_models" in data
    assert "available_models" in data
    assert isinstance(data["loaded_models"], list)
