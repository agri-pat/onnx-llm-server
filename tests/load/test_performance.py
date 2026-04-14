"""Load tests for performance validation."""

import asyncio
import time

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_concurrent_requests(async_client: AsyncClient):
    """Test handling concurrent requests."""
    num_requests = 10

    async def make_request(i: int):
        response = await async_client.post(
            "/generate",
            json={"prompt": f"Test prompt {i}", "max_tokens": 10},
        )
        return response.status_code

    start_time = time.perf_counter()
    results = await asyncio.gather(*[make_request(i) for i in range(num_requests)])
    total_time = time.perf_counter() - start_time

    # All requests should complete (may fail due to no model, but shouldn't crash)
    assert len(results) == num_requests

    # Should handle requests in reasonable time
    assert total_time < 10.0  # 10 seconds max for 10 requests


@pytest.mark.asyncio
async def test_request_latency(async_client: AsyncClient):
    """Test individual request latency."""
    # Make request and measure time
    start_time = time.perf_counter()
    response = await async_client.post(
        "/generate",
        json={"prompt": "Hello, world!", "max_tokens": 10},
    )
    latency_ms = (time.perf_counter() - start_time) * 1000

    # Request should complete quickly (even if it fails)
    assert latency_ms < 1000  # < 1 second for request processing


@pytest.mark.asyncio
async def test_health_check_performance(async_client: AsyncClient):
    """Test health check endpoint performance."""
    num_requests = 100

    start_time = time.perf_counter()
    for _ in range(num_requests):
        await async_client.get("/health/live")
    total_time = time.perf_counter() - start_time

    avg_latency_ms = (total_time / num_requests) * 1000

    # Health checks should be very fast
    assert avg_latency_ms < 10  # < 10ms average


@pytest.mark.asyncio
async def test_metrics_endpoint_performance(async_client: AsyncClient):
    """Test metrics endpoint performance."""
    num_requests = 50

    start_time = time.perf_counter()
    for _ in range(num_requests):
        await async_client.get("/metrics")
    total_time = time.perf_counter() - start_time

    avg_latency_ms = (total_time / num_requests) * 1000

    # Metrics should be fast
    assert avg_latency_ms < 50  # < 50ms average
