# Tasks: ONNX LLM Inference Server

**Input**: Design documents from `.specify/memory/`
**Prerequisites**: plan.md, spec.md

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1-US5)

---

## Phase 1: Setup

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project directory structure per implementation plan
- [ ] T002 Initialize Python project with pyproject.toml (FastAPI, ONNX Runtime, Pydantic)
- [ ] T003 [P] Create config/default.yaml with server defaults
- [ ] T004 [P] Create config/models.yaml template for model definitions
- [ ] T005 [P] Create Dockerfile for containerized deployment
- [ ] T006 [P] Create .gitignore for Python project

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before user stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T007 Create src/__init__.py and src/main.py FastAPI app skeleton
- [ ] T008 Create src/config.py with pydantic-settings configuration management
- [ ] T009 [P] Create src/observability/metrics.py with Prometheus metric definitions
- [ ] T010 [P] Create src/observability/health.py with health check logic
- [ ] T011 [P] Create src/middleware/error_handler.py with global exception handling
- [ ] T012 [P] Create src/middleware/request_logger.py with structlog integration
- [ ] T013 Create src/inference/engine.py with abstract InferenceEngine interface
- [ ] T014 Create src/models/registry.py for available models registry
- [ ] T015 Create tests/conftest.py with pytest fixtures

**Checkpoint**: Foundation ready - user story implementation can begin

---

## Phase 3: User Story 1 - Basic Text Generation (Priority: P1) 🎯 MVP

**Goal**: Single prompt text generation via POST /generate

**Independent Test**: POST to /generate with prompt, receive completion

### Tests for User Story 1

- [ ] T016 [P] [US1] Create tests/unit/test_engine.py for InferenceEngine unit tests
- [ ] T017 [P] [US1] Create tests/integration/test_generate.py for /generate endpoint tests

### Implementation for User Story 1

- [ ] T018 [P] [US1] Create src/api/routes/__init__.py with router setup
- [ ] T019 [P] [US1] Create src/api/dependencies.py with model getter dependency
- [ ] T020 [US1] Implement src/inference/onnx_backend.py ONNX Runtime backend
- [ ] T021 [US1] Implement src/inference/tokenizer.py tokenizer management
- [ ] T022 [US1] Create src/api/routes/generate.py with POST /generate endpoint
- [ ] T023 [US1] Add request validation and error handling for generation
- [ ] T024 [US1] Add latency tracking and response metadata

**Checkpoint**: Basic text generation functional and testable independently

---

## Phase 4: User Story 2 - Model Management (Priority: P1)

**Goal**: Load, unload, and list models via API

**Independent Test**: Use /models endpoints to manage model lifecycle

### Tests for User Story 2

- [ ] T025 [P] [US2] Create tests/unit/test_models.py for model manager tests
- [ ] T026 [P] [US2] Create tests/integration/test_models_api.py for /models endpoints

### Implementation for User Story 2

- [ ] T027 [P] [US2] Create src/models/loader.py with model loading logic
- [ ] T028 [US2] Implement src/models/manager.py for model lifecycle management
- [ ] T029 [US2] Create src/api/routes/models.py with GET /models, POST /models/load, POST /models/unload
- [ ] T030 [US2] Add model loading error handling and status tracking

**Checkpoint**: Model management functional, can load/unload models at runtime

---

## Phase 5: User Story 3 - Batched Inference (Priority: P2)

**Goal**: Multiple prompts in single request for throughput

**Independent Test**: POST /generate/batch with multiple prompts

### Tests for User Story 3

- [ ] T031 [P] [US3] Create tests/integration/test_batch.py for batch endpoint

### Implementation for User Story 3

- [ ] T032 [US3] Implement src/inference/batcher.py for request batching
- [ ] T033 [US3] Add POST /generate/batch endpoint to src/api/routes/generate.py
- [ ] T034 [US3] Add batch-specific error handling (partial failures)

**Checkpoint**: Batch inference functional

---

## Phase 6: User Story 4 - Streaming Generation (Priority: P2)

**Goal**: Real-time token streaming via SSE

**Independent Test**: Connect to /generate/stream SSE endpoint

### Tests for User Story 4

- [ ] T035 [P] [US4] Create tests/integration/test_stream.py for streaming endpoint

### Implementation for User Story 4

- [ ] T036 [US4] Add streaming support to src/inference/onnx_backend.py
- [ ] T037 [US4] Create GET /generate/stream SSE endpoint in src/api/routes/generate.py
- [ ] T038 [US4] Add streaming-specific error handling and cleanup

**Checkpoint**: Streaming generation functional

---

## Phase 7: User Story 5 - Health & Metrics (Priority: P2)

**Goal**: Health checks and Prometheus metrics for operations

**Independent Test**: GET /health and GET /metrics

### Tests for User Story 5

- [ ] T039 [P] [US5] Create tests/integration/test_health.py for health/metrics endpoints

### Implementation for User Story 5

- [ ] T040 [US5] Create src/api/routes/health.py with GET /health
- [ ] T041 [US5] Create src/api/routes/metrics.py with GET /metrics (Prometheus)
- [ ] T042 [US5] Wire health checks to model manager status
- [ ] T043 [US5] Add request latency metrics to generation endpoints

**Checkpoint**: Health and metrics operational

---

## Phase 8: Polish & Cross-Cutting

**Purpose**: Production readiness improvements

- [ ] T044 [P] Create README.md with usage documentation
- [ ] T045 [P] Add OpenAPI documentation enhancements (examples, descriptions)
- [ ] T046 Configure CORS middleware for web access
- [ ] T047 Add rate limiting middleware (optional)
- [ ] T048 Create tests/load/test_performance.py for load testing
- [ ] T049 Validate all endpoints with quickstart examples

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational
  - US1 and US2 can proceed in parallel (both P1)
  - US3, US4, US5 can proceed in parallel (all P2)
- **Polish (Phase 8)**: After all user stories

### Within Each User Story

- Tests first (verify they fail)
- Core implementation
- Endpoint creation
- Error handling and logging

---

## Implementation Strategy

### MVP (US1 + US2 only)

1. Complete Phase 1 + 2 (Setup + Foundation)
2. Complete Phase 3 (US1 - Basic Generation)
3. Complete Phase 4 (US2 - Model Management)
4. **STOP and VALIDATE**: Can load model and generate text
5. Deploy MVP

### Full Release

1. Complete MVP
2. Add US3 (Batch), US4 (Stream), US5 (Health/Metrics) in parallel
3. Complete Polish phase
4. Load test and validate performance targets
