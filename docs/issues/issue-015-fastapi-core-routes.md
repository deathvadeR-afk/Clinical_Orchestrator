# issue-015 — FastAPI Routes: Upload, Run, Status, Push

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-008, issue-013, issue-014, issue-002

## Description

Wire the core FastAPI routes that drive the eCRF agent pipeline: PDF upload, extraction run, state status, and RAVE push. These routes are the API surface the Streamlit frontend and any external caller uses. The slice is complete when a full round-trip — upload PDF → run extraction → push to RAVE — succeeds via HTTP with no Streamlit involved, proven by integration tests using `httpx`.

## Acceptance Criteria

- [ ] `backend/routers/ecrf.py` registered on `backend/main.py` with prefix `/api/ecrf`

- [ ] `POST /api/ecrf/upload`
  - Accepts `multipart/form-data` with `file` (PDF) and `study_id` (str)
  - Saves PDF to `UPLOAD_DIR/{study_id}/{filename}`
  - Creates `protocol_documents` row with `processing_status="uploading"`
  - Enqueues Celery task: invoke `pdf_ingest` + `rag_retrieval` nodes with new `thread_id`
  - Returns `{ "thread_id": str, "document_id": str, "status": "processing" }`

- [ ] `POST /api/ecrf/run/{thread_id}`
  - Resumes graph to execute `llm_extraction` + `validation` nodes
  - Returns `{ "approved_count": int, "pending_count": int, "thread_id": str }`

- [ ] `GET /api/ecrf/status/{thread_id}`
  - Reads `AgentState` from PostgreSQL checkpointer
  - Returns full `AgentState` as JSON

- [ ] `POST /api/ecrf/push/{thread_id}`
  - Resumes graph to execute `rave_push` + `feedback_embed` nodes
  - Returns `{ "rave_ecrf_id": str, "feedback_count": int, "status": "complete" }`

- [ ] `GET /api/ecrf/specs/{study_id}`
  - Queries `ecrf_specifications` table, returns all rows for `study_id`

- [ ] `pytest tests/test_ecrf_routes.py` passes all integration tests using `httpx.AsyncClient` with `app` fixture

## Test

```
tests/test_ecrf_routes.py
  - test_upload_returns_thread_id
  - test_upload_creates_protocol_document_row
  - test_run_returns_approved_and_pending_counts
  - test_status_returns_agent_state
  - test_push_returns_rave_ecrf_id
  - test_specs_returns_list_for_study_id
```

## Out of Scope

- Review queue endpoints (issue-016)
- Feedback log endpoint (issue-016)
- Streamlit pages (issues 018–022)
