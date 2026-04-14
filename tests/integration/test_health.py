"""Integration tests for health endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_health_endpoint(test_client: TestClient):
    """Test health check endpoint."""
    response = test_client.get("/health")

    # May be 503 if no models loaded
    assert response.status_code in [200, 503]
    data = response.json()
    assert "status" in data


def test_health_live_endpoint(test_client: TestClient):
    """Test liveness endpoint always returns 200."""
    response = test_client.get("/health/live")

    assert response.status_code == 200
    data = response.json()
    assert data["alive"] is True


def test_health_ready_endpoint(test_client: TestClient):
    """Test readiness endpoint."""
    response = test_client.get("/health/ready")

    # May be 503 if no models loaded
    assert response.status_code in [200, 503]
    data = response.json()
    assert "ready" in data


def test_metrics_endpoint(test_client: TestClient):
    """Test Prometheus metrics endpoint."""
    response = test_client.get("/metrics")

    assert response.status_code == 200
    # Should be prometheus text format
    assert "text/plain" in response.headers.get("content-type", "")
