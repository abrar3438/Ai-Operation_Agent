# AI Operations Agent API

Complete implementation of the AI Operations Agent — a controlled AI operations assistant with LangGraph workflow, approval-gated actions, evaluation harness, and synthetic operational data.

## Features Implemented

- **Model Adapter** — OpenAI-compatible adapter with env-driven config, secret-safe errors, fake adapter for tests
- **Typed Contracts** — Pydantic schemas for agent requests, tool calls, tool results, run status, structured errors
- **Read-Only Tools** — `get_customer`, `get_order`, `search_database` (schema-bound filters), `search_documents` (LIKE + token fallback), `calculate` (6-op allowlist)
- **Action Proposals** — `create_ticket`, `send_report` as pending approvals only (no side effects until approved)
- **LangGraph Workflow** — normalize → plan → dispatch → handle → final with budgets, `fresh` stale-call guard, citations/no-answer policy
- **State & Memory** — Transient `GraphState` with bounds/retention, checkpointing (InMemory/Postgres), secret-free snapshots
- **Validation & Retries** — Typed `ErrorCategory`, bounded retries (429/5xx only), timeouts, safe fallbacks
- **Scenario Runner** — Versioned synthetic cases, deterministic fake adapter, metrics capture
- **Human Approval** — API endpoints (list/get/approve/reject), atomic transitions, idempotency, rejection = zero side effects
- **Routing & Fallbacks** — Strict allowlist, clarifying questions for missing info, no unsafe fallbacks
- **Redis Caching** — Namespaced keys, schema versioning, TTLs, eligible read-only tools only, graceful degradation
- **Run Tracing** — Correlation IDs, chronological tool events, sanitized inputs, redaction, run history/detail APIs
- **Evaluation** — Versioned runner, task completion/safety/latency metrics, JSON + Markdown reports
- **Full API Integration** — Endpoints for runs, approvals, evaluations, health/readiness

## Layout

```text
apps/api/
├── pyproject.toml
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
├── src/app/
│   ├── main.py                    # FastAPI app factory and router wiring
│   ├── config.py                  # Typed environment configuration (pydantic-settings)
│   ├── logging.py                 # Structured logging with redaction
│   ├── api/v1/
│   │   ├── health.py              # /health/live and /health/ready
│   │   ├── runs.py                # Agent run submission, history, detail
│   │   ├── approvals.py           # Approval inbox and decisions
│   │   └── evals.py               # Evaluation runner and reports
│   ├── agent/
│   │   ├── state.py               # Typed GraphState, bounds, sanitization
│   │   ├── nodes.py               # normalize, plan, dispatch, handle, final
│   │   └── graph.py               # StateGraph builder, checkpointing
│   ├── models/
│   │   ├── adapter.py             # ModelAdapter ABC, ModelConfig, contracts
│   │   ├── openai_adapter.py      # OpenAI-compatible implementation
│   │   ├── contracts.py           # RunStatus, ToolCallStatus, ErrorCategory, AgentRequest, ToolCallRequest, ToolResult
│   │   └── fake_adapter.py        # Deterministic FakeModelAdapter for tests
│   ├── tools/
│   │   ├── registry.py            # ToolRegistry, input schemas for all 7 tools
│   │   └── executor.py            # ToolExecutor with caching, DB repos, proposals
│   ├── db/
│   │   ├── models.py              # SQLAlchemy models (10 tables)
│   │   ├── schemas.py             # CustomerSummary, OrderSummary, DocumentSummary
│   │   ├── repositories.py        # DB queries, approval/ticket logic
│   │   ├── session.py             # Engine/session factory, ping_ready
│   │   └── seed_data.py           # Synthetic fixture data
│   ├── cache/
│   │   ├── redis_client.py        # Redis client + ping_ready
│   │   └── service.py             # CacheService with namespaced keys
│   ├── actions/
│   │   └── executor.py            # MockActionExecutor (post-approval only)
│   └── evals/
│       ├── schemas.py             # Scenario schema
│       ├── data_v1.py             # 5 synthetic evaluation cases
│       ├── runner.py              # ScenarioRunner
│       └── evaluation_service.py  # EvaluationService with metrics
├── scripts/
│   ├── seed.py                    # Idempotent DB seed (waits, migrates, upserts)
│   └── wait_for_deps.py           # Compose healthcheck helper
└── tests/
    ├── conftest.py                # Shared fixtures (SQLite + seed)
    ├── test_config.py
    ├── test_health.py
    ├── test_model_adapter.py
    ├── test_tools.py
    ├── test_graph_baseline.py
    ├── test_task005_registry.py
    ├── test_task005_docs_and_calc.py
    ├── test_task006_action_proposals.py
    ├── test_task007_state_memory.py
    ├── test_task008_error_handling.py
    ├── test_task009_scenario_runner.py
    ├── test_task010_approvals_lifecycle.py
    ├── test_task011_router_fallbacks.py
    ├── test_task012_redis_caching.py
    ├── test_task013_run_traces.py
    ├── test_task014_evaluations.py
    ├── test_task015_fault_injection.py
    ├── test_task015_api_integration.py
    ├── test_evals_harness.py
    └── test_schema.py
```

## Local Commands

```bash
uv sync --group dev
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Database Seed (Synthetic, Idempotent)

Seeding only touches the development database named in `DATABASE_URL` and never drops tables. It upserts the bundled synthetic customers, orders, and documents, so running it twice cannot create duplicates:

```bash
uv run python scripts/seed.py
uv run python scripts/seed.py --database-url "postgresql+psycopg://postgres:postgres@localhost:5433/agentdb"
```

Apply migrations before seeding (the seed command also upgrades first):

```bash
uv run alembic upgrade head
uv run python scripts/seed.py
```

Database configuration follows the project `.env.example` and `docker-compose.yml`. Actual connection values live in `.env`, which is never committed.

## Test Coverage

**127 tests passing** covering:
- Config, health, model adapter, contracts
- All 7 tools (get_customer, get_order, search_database, search_documents, calculate, create_ticket, send_report)
- LangGraph baseline workflow, state/memory, error handling
- Scenario runner with 5 v1 cases
- Approval lifecycle (pending → approved → executed, pending → rejected → not executed)
- Router/fallbacks, Redis caching, run traces, evaluations
- Fault injection (timeout, retry exhaustion, step limits, Redis outage fallback)
- API integration tests