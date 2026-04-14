# ONNX LLM Inference Server

A FastAPI-based HTTP server for serving Large Language Models using ONNX Runtime.

## Features

- **Low-latency inference**: Optimized for fast text generation
- **Model management**: Dynamic loading/unloading of models
- **Batched inference**: Multiple prompts in single request
- **Streaming**: Real-time token generation via SSE
- **Prometheus metrics**: Built-in observability
- **Health checks**: Kubernetes-ready endpoints

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd onnx-llm-server

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Server

```bash
# Development
uvicorn src.main:app --reload

# Production
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### Docker

```bash
# Build
docker build -t onnx-llm-server .

# Run
docker run -p 8000:8000 -v ./models:/app/models onnx-llm-server
```

## API Endpoints

### Generate Text

```bash
# Single prompt
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello, world!"}'

# With parameters
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "The quick brown fox",
    "max_tokens": 100,
    "temperature": 0.7,
    "top_p": 0.9
  }'
```

### Batch Generation

```bash
curl -X POST http://localhost:8000/generate/batch \
  -H "Content-Type: application/json" \
  -d '{"prompts": ["Hello", "World"]}'
```

### Streaming

```bash
curl -N http://localhost:8000/generate/stream?prompt=Hello
```

### Model Management

```bash
# List models
curl http://localhost:8000/models

# Load a model
curl -X POST http://localhost:8000/models/load \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt2-small"}'

# Unload a model
curl -X POST http://localhost:8000/models/unload \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt2-small"}'
```

### Health & Metrics

```bash
# Health check
curl http://localhost:8000/health

# Readiness
curl http://localhost:8000/health/ready

# Prometheus metrics
curl http://localhost:8000/metrics
```

## Configuration

Configuration is loaded from `config/default.yaml` and can be overridden with environment variables:

```bash
# Server settings
export ONNX_LLM_SERVER__HOST=0.0.0.0
export ONNX_LLM_SERVER__PORT=8000

# Inference settings
export ONNX_LLM_INFERENCE__MAX_TOKENS=512
export ONNX_LLM_INFERENCE__TEMPERATURE=0.7
```

### Adding Models

Edit `config/models.yaml`:

```yaml
models:
  my-model:
    path: "models/my-model.onnx"
    tokenizer: "gpt2"
    max_length: 2048
    description: "My custom model"
    enabled: true
```

## Performance

Target performance metrics:
- P50 inference latency: < 100ms
- P99 inference latency: < 500ms
- Model load time: < 5s
- Concurrent requests: 100+

## Development

### Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# With coverage
pytest --cov=src
```

### Code Quality

```bash
# Linting
ruff check src/

# Type checking
mypy src/
```

## License

MIT
