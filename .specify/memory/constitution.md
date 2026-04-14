# ONNX LLM Server Constitution

## Core Principles

### I. Performance First

Low-latency inference is the primary objective. All design decisions MUST be evaluated against their impact on inference latency.

- Batched inference MUST be supported for throughput optimization
- Memory management MUST be efficient - no unnecessary copies
- Model loading MUST be lazy and cached appropriately
- Quantization support MUST be available for reduced memory footprint
- Response time targets: P50 < 100ms, P99 < 500ms for standard models

### II. Reliability & Graceful Degradation

The service MUST remain operational under adverse conditions.

- Invalid inputs MUST be rejected with clear error messages (never crash)
- Model loading failures MUST fall back to previously loaded model if available
- Resource exhaustion MUST trigger circuit breakers, not cascade failures
- All errors MUST be recoverable without service restart
- Health checks MUST accurately reflect service capability to serve requests

### III. Extensibility & Backend Flexibility

Support multiple execution backends without API changes.

- ONNX Runtime MUST be the primary backend
- Additional backends (TensorRT, OpenVINO) MUST be supported via plugin architecture
- Model format conversion MUST be transparent to the API consumer
- Configuration MUST be externalized (environment variables, config files)
- New model support MUST not require code changes, only configuration

### IV. Safety & Resource Governance

Protect the service and system from malicious or accidental abuse.

- Input validation MUST reject malformed requests before processing
- Token/sequence length limits MUST be configurable and enforced
- Request timeouts MUST prevent runaway inference
- Memory limits MUST be enforced per-request and globally
- Rate limiting MUST be available but optional

### V. Observability & Operations

Production-ready observability is non-negotiable.

- Structured logging (JSON) MUST be supported
- Prometheus metrics MUST be exposed for: request latency, throughput, error rates, memory usage, queue depth
- Health endpoint MUST exist at `/health`
- Model management endpoints MUST exist at `/models/*`
- Request tracing (correlation IDs) MUST be supported

## Performance Standards

Inference latency requirements:
- Cold start (first request): < 5s including model load
- Warm inference: < 100ms P50 for models < 1B parameters
- Batched inference: Linear scaling up to optimal batch size

Resource constraints:
- Memory: Configurable maximum, default 80% of available GPU/system memory
- CPU: Background tasks MUST NOT interfere with inference threads
- GPU: Memory pool MUST be managed centrally

## Development Workflow

Testing requirements:
- Unit tests: All core logic MUST have >90% coverage
- Integration tests: API endpoints MUST be tested against real inference
- Load tests: Performance characteristics MUST be validated before release
- Model tests: Sample inference MUST be validated for each supported model type

Code quality:
- Type hints MUST be used throughout (Python 3.10+)
- Async/await MUST be used for I/O operations
- Dependencies MUST be pinned with hashes
- API changes MUST follow semantic versioning

## Governance

This constitution supersedes all other practices. Amendments require:
1. Documented rationale with performance impact analysis
2. Approval from project maintainer
3. Migration plan for any breaking changes

All code changes MUST be validated against these principles before merge.

**Version**: 1.0.0 | **Ratified**: 2026-04-14 | **Last Amended**: 2026-04-14
