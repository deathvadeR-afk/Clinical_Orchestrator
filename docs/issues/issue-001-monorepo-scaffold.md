# issue-001 — Monorepo Scaffold & Dev Environment

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** None — start here

## Description

Stand up the full bare-metal development environment: directory structure, Python dependencies, environment config, and a passing health check reachable from the browser. This is the foundation every other issue depends on. The slice is complete when `GET /health` returns `200` from a running FastAPI server and all config is loaded from `.env`.

## Acceptance Criteria

- [ ] Monorepo directory structure created: `backend/`, `agents/ecrf/`, `workers/`, `rave_mock/`, `frontend/pages/`, `shared/db/`, `shared/schemas/`, `scripts/`, `tests/`, `data/`, `issues/`
- [ ] `pyproject.toml` (or `requirements.txt`) lists all dependencies: `fastapi`, `uvicorn`, `langgraph`, `langchain`, `groq`, `chromadb`, `celery`, `redis`, `sqlalchemy`, `alembic`, `psycopg2-binary`, `pymupdf`, `streamlit`, `pytest`, `pytest-asyncio`, `httpx`, `python-dotenv`
- [ ] `.env.example` contains all 17 env vars from PRD Section 12 with placeholder values and comments
- [ ] `.env` is populated with real local values (gitignored)
- [ ] `backend/main.py` — FastAPI app with `GET /health` returning `{ "status": "ok", "version": "1.0" }`
- [ ] `pytest tests/test_health.py` passes (asserts 200 + correct JSON body)
- [ ] `uvicorn backend.main:app --reload` starts without errors

## Test

```
tests/test_health.py
  - test_health_returns_200
  - test_health_returns_correct_body
```

## Out of Scope

- Docker Compose (deferred to demo)
- Any agent logic
- Database connection (issue-002)
