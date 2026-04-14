"""Integration tests for generate endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_root_endpoint(test_client: TestClient):
    """Test root endpoint returns API info."""
    response = test_client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "ONNX LLM Inference Server"
    assert data["docs"] == "/docs"
    assert data["health"] == "/health"


def test_generate_no_model_loaded(test_client: TestClient):
    """Test generation when no model is loaded."""
    response = test_client.post(
        "/generate",
        json={"prompt": "Hello, world!"},
    )

    # Should fail with 400 or 503 depending on error handling
    assert response.status_code in [400, 503]


def test_generate_validation_empty_prompt(test_client: TestClient):
    """Test validation rejects empty prompt."""
    response = test_client.post(
        "/generate",
        json={"prompt": ""},
    )

    assert response.status_code == 422


def test_generate_validation_invalid_temperature(test_client: TestClient):
    """Test validation rejects invalid temperature."""
    response = test_client.post(
        "/generate",
        json={
            "prompt": "Hello",
            "temperature": 3.0,  # Invalid: > 2.0
        },
    )

    assert response.status_code == 422


def test_generate_validation_invalid_max_tokens(test_client: TestClient):
    """Test validation rejects invalid max_tokens."""
    response = test_client.post(
        "/generate",
        json={
            "prompt": "Hello",
            "max_tokens": 10000,  # Invalid: > 2048
        },
    )

    assert response.status_code == 422


def test_batch_generate_validation(test_client: TestClient):
    """Test batch generation validation."""
    response = test_client.post(
        "/generate/batch",
        json={"prompts": []},  # Invalid: empty list
    )

    assert response.status_code == 422


def test_batch_generate_too_many_prompts(test_client: TestClient):
    """Test batch generation rejects too many prompts."""
    prompts = [f"Prompt {i}" for i in range(100)]  # Max is 32
    response = test_client.post(
        "/generate/batch",
        json={"prompts": prompts},
    )

    assert response.status_code == 422
