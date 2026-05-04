# issue-005 — Mock RAVE EDC Microservice

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-001

## Description

Build the Mock RAVE EDC microservice as a standalone FastAPI app on port `:8002`. It accepts an eCRF specification payload, stores it in-memory, and returns a UUID as `new_db_ECRF_id`. This slice is complete when the mock service is independently runnable and all endpoints return correct responses — proving the eCRF agent has a real HTTP dependency to push to from day one.

## Acceptance Criteria

- [ ] `rave_mock/main.py` — standalone FastAPI app configured to run on port `RAVE_MOCK_PORT` (default `8002`)
- [ ] `POST /api/rave/import` — accepts `List[eCRFSpec]` body, stores in-memory dict keyed by generated UUID, returns `{ "new_db_ECRF_id": "<uuid>", "status": "imported" }`
- [ ] `GET /api/rave/batch-export` — returns all stored specs as `List[eCRFSpec]`
- [ ] `pytest tests/test_rave_mock.py` passes using `httpx.AsyncClient` against the running service — asserts 200 on import, asserts returned `new_db_ECRF_id` is valid UUID, asserts batch-export returns the previously imported spec
- [ ] `uvicorn rave_mock.main:app --port 8002 --reload` starts independently without the main backend running

## Test

```
tests/test_rave_mock.py
  - test_import_returns_200_with_uuid
  - test_import_stores_spec
  - test_batch_export_returns_imported_spec
  - test_import_multiple_specs
```

## Out of Scope

- Persistence (in-memory only — no DB for mock service)
- Authentication
- Real RAVE API compatibility beyond shape of response
