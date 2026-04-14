"""Prometheus metrics definitions."""

from prometheus_client import Counter, Histogram, Gauge, REGISTRY, PROCESS_COLLECTOR, PLATFORM_COLLECTOR, GC_COLLECTOR

# Request metrics
REQUEST_COUNT = Counter(
    "onnx_llm_requests_total",
    "Total count of inference requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "onnx_llm_request_latency_seconds",
    "Request latency in seconds",
    ["endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

# Inference metrics
INFERENCE_LATENCY = Histogram(
    "onnx_llm_inference_latency_seconds",
    "Inference latency in seconds",
    ["model"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
)

TOKENS_GENERATED = Counter(
    "onnx_llm_tokens_generated_total",
    "Total tokens generated",
    ["model"],
)

# Model metrics
MODEL_LOADED = Gauge(
    "onnx_llm_model_loaded",
    "Whether a model is currently loaded",
    ["model"],
)

MODEL_LOAD_TIME = Histogram(
    "onnx_llm_model_load_seconds",
    "Model load time in seconds",
    ["model"],
    buckets=[0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0],
)

# Batch metrics
BATCH_SIZE = Histogram(
    "onnx_llm_batch_size",
    "Batch size distribution",
    buckets=[1, 2, 4, 8, 16, 32],
)

# Queue metrics
QUEUE_DEPTH = Gauge(
    "onnx_llm_queue_depth",
    "Current request queue depth",
)

# Error metrics
ERROR_COUNT = Counter(
    "onnx_llm_errors_total",
    "Total count of errors",
    ["type", "endpoint"],
)


def setup_metrics():
    """Setup metrics by ensuring collectors are registered."""
    # The prometheus_client automatically registers metrics when they're created
    # This function exists for future extensibility
    pass


def record_request(method: str, endpoint: str, status: int):
    """Record a request metric."""
    REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=status).inc()


def record_latency(endpoint: str, latency_seconds: float):
    """Record request latency."""
    REQUEST_LATENCY.labels(endpoint=endpoint).observe(latency_seconds)


def record_inference(model: str, latency_seconds: float, tokens: int):
    """Record inference metrics."""
    INFERENCE_LATENCY.labels(model=model).observe(latency_seconds)
    TOKENS_GENERATED.labels(model=model).inc(tokens)


def set_model_loaded(model: str, loaded: bool):
    """Set model loaded status."""
    MODEL_LOADED.labels(model=model).set(1 if loaded else 0)


def record_model_load(model: str, load_time_seconds: float):
    """Record model load time."""
    MODEL_LOAD_TIME.labels(model=model).observe(load_time_seconds)


def record_batch_size(size: int):
    """Record batch size."""
    BATCH_SIZE.observe(size)


def set_queue_depth(depth: int):
    """Set current queue depth."""
    QUEUE_DEPTH.set(depth)


def record_error(error_type: str, endpoint: str):
    """Record an error."""
    ERROR_COUNT.labels(type=error_type, endpoint=endpoint).inc()
