# DM Agents — eCRF Design Agent
## Product Requirements Document · Phase 1
**Status:** DRAFT  
**Version:** v1.0  
**Date:** May 2026  
**Author:** Sagar — Solo Build

---

## 1. Purpose & Scope

### 1.1 Document Purpose

This PRD defines the complete requirements, architecture decisions, acceptance criteria, and implementation tasks for the eCRF Design Agent — the first agent built in the DM Agents clinical trial data management platform. It supersedes the architecture background documents and is the single source of truth for Phase 1 implementation.

### 1.2 Build Context

| Key | Value |
|-----|-------|
| **Builder** | Solo developer. No team dependencies, no sprint ceremonies. Ship when done. |
| **Deadline** | No hard deadline. Quality over calendar. Dockerisation deferred to demo time. |
| **Agent Order** | eCRF first — validates the RAG + LLM + validation + human-review pipeline that Query and Risk agents inherit. |
| **Stack** | Fully locked: FastAPI, LangGraph, Groq (Llama 3.1-8B + 3.3-70B), ChromaDB, Celery, Redis, PostgreSQL, Streamlit. |

### 1.3 What This PRD Covers

- **Phase 0** — Infrastructure setup (bare-metal local dev environment)
- **Phase 1** — eCRF Design Agent: full LangGraph state machine, RAG pipeline, human-in-the-loop interrupt, rework loop, feedback RAG
- Acceptance criteria per task (TDD: failing test first, then implementation)
- Done definition: eCRF agent is complete when the feedback RAG loop is verified end-to-end

### 1.4 Out of Scope

- Query Management Agent (Phase 2) — dedicated Grill Me session when ready
- Risk Monitoring Agent (Phase 3) — dedicated Grill Me session when ready
- Docker Compose setup (deferred to demo time)
- Celery Beat scheduler (only used by Risk Agent in Phase 3)
- Real RAVE EDC integration (Mock RAVE only for Phase 1)

### 1.5 User Stories

- As a **clinical data manager**, I can upload a protocol PDF so that the system automatically extracts and maps eCRF fields to CDISC CDASH standards.
- As a **clinical data manager**, I can review and approve or reject low-confidence field extractions so that only validated fields are submitted to the EDC system.
- As a **clinical data manager**, I can provide a correction reason when rejecting a field so that the agent re-extracts with my correction in mind.
- As a **clinical data manager**, I can push an approved eCRF specification to the EDC system so that the trial database is configured correctly.
- As a **clinical data manager**, I can view the feedback log so that I can audit every correction made during a session.
- As the **system**, I can embed every reviewer correction into ChromaDB so that future extractions in the same session benefit from prior decisions.

---

## 2. Locked Architecture Decisions

All decisions resolved in the pre-PRD Grill Me session. Not open for revision during Phase 1.

| Decision | Resolution |
|----------|-----------|
| **Local Dev** | Bare-metal: pip install, psql, redis-server, chromadb run directly. No Docker during dev. Dockerise at demo time only. |
| **CDASH Seeding** | NCI FTP CDASH controlled terminology Excel → parse → embed all CDASH variables as ChromaDB documents. Free, no account required. |
| **Groq Key** | Ready, loaded, tested. Models: `llama-3.1-8b-instant` (classification), `llama-3.3-70b-versatile` (extraction). |
| **Mock RAVE API** | Separate FastAPI microservice on `:8002`. Endpoints: `POST /api/rave/import`, `GET /api/rave/batch-export`. Treated as a real external dependency from day one. |
| **Interrupt Mechanism** | LangGraph native `interrupt()` + PostgreSQL checkpointer. Graph pauses in-place, state survives process restarts, resume via `Command` injection. |
| **Celery Division** | Celery Worker: async agent task execution triggered by FastAPI. Celery Beat: nightly Risk Agent scheduler (Phase 3 only). eCRF and Query agents do not use Beat. |
| **Streamlit Structure** | Multi-page app. Separate `.py` file per page in `pages/` directory. Shared `api_client.py` handles all FastAPI calls. Pages are thin renderers only. |
| **Repo Structure** | Monorepo. Directories: `backend/`, `rave_mock/`, `frontend/`, `agents/`, `workers/`, `shared/`. |
| **Confidence Scoring** | Hybrid: LLM self-reports confidence float in JSON. ValidationAgent cross-checks against ChromaDB CDASH. Final score = `0.6 × llm_confidence + 0.4 × validation_score`. |
| **Rework Context** | Full conversation-style: `"You previously extracted {field} as {value}. The reviewer rejected this because {reason}. Re-extract with this correction in mind."` |
| **Testing** | Full TDD. Failing test first, then implementation. `pytest` throughout. No exceptions. |
| **Feedback Loop** | Active RAG. Reviewer decisions embedded into ChromaDB `exemplars` collection immediately. Agent uses exemplars on next extraction run in the same session. |
| **Synthetic Data** | Synthea as base for 200-patient APEX-301 dataset. Custom Python error injection layer seeds 147 specific anomalies across 8 sites. |
| **Done Definition** | eCRF agent done when: happy path works + rework loop tested + TDD coverage complete + feedback RAG verified (second run demonstrably improved). |

---

## 3. Repository & Directory Structure

### 3.1 Top-Level Monorepo Layout

```
dm-agents/
├── backend/          # FastAPI main application, routes, models, DB layer
├── agents/           # LangGraph agent graphs — one sub-directory per agent
│   └── ecrf/
│       ├── graph.py  # LangGraph StateGraph definition
│       ├── nodes.py  # All 8 node functions
│       └── state.py  # AgentState TypedDict
├── workers/          # Celery task definitions and Beat schedule
├── rave_mock/        # Mock RAVE EDC microservice (FastAPI, port :8002)
├── frontend/         # Streamlit multi-page app
│   ├── Home.py
│   ├── api_client.py # All HTTP calls to FastAPI backend
│   └── pages/
│       └── 1_eCRF_Design.py
├── shared/           # Pydantic schemas, DB models, config, constants
│   ├── db/
│   │   └── models.py
│   └── schemas/
│       └── ecrf.py
├── scripts/          # CDASH seeding, Synthea data generation, error injection
│   ├── seed_chromadb.py
│   └── generate_apex301.py
├── tests/            # Mirrors src structure
│   ├── test_agents/
│   ├── test_backend/
│   └── test_scripts/
├── data/             # Local data files (gitignored)
│   ├── uploads/
│   ├── chromadb/
│   └── apex301.csv
├── issues/           # This directory — PRD and issue markdown files
├── docker-compose.yml
└── .env.example
```

---

## 4. Database Schema (PostgreSQL 16)

Tables marked `[Phase 2+]` are created in Phase 0 migration but not populated until later phases.

| Table | Key Columns | Phase |
|-------|-------------|-------|
| `studies` | id, protocol_id, title, phase, therapeutic_area, status, created_at | Phase 0 |
| `protocol_documents` | id, study_id, filename, file_path, file_size, processing_status, uploaded_at | Phase 0 |
| `ecrf_specifications` | id, study_id, document_id, field_name, cdash_variable, data_type, domain, required, permissible_values, edit_check, confidence_score, validation_status, rave_ecrf_id, created_at | Phase 1 |
| `review_queue` | id, agent_type, item_id, study_id, item_data, confidence_score, status, rejection_reason, correction_context, created_at, resolved_at | Phase 1 |
| `feedback_log` | id, agent_type, study_id, original_extraction, correction, reviewer_id, created_at, embedded_at | Phase 1 |
| `data_queries` | id, study_id, patient_id, field_name, query_text, severity, status, auto_closed, created_at, closed_at | Phase 2+ |
| `patients` | id, study_id, site_id, patient_code, enrollment_date, status | Phase 2+ |
| `sites` | id, study_id, site_code, site_name, country, region, risk_score, risk_level | Phase 2+ |
| `risk_scores` | id, site_id, study_id, score, contributing_factors, shap_values, computed_at | Phase 2+ |
| `site_alerts` | id, site_id, alert_type, severity, narrative, acknowledged, created_at | Phase 2+ |
| `audit_log` | id, table_name, record_id, action, old_value, new_value, user_id, timestamp | Phase 0 |
| `users` | id, email, role, name, created_at | Phase 0 |

---

## 5. ChromaDB Collections

| Collection | Document Shape | Seeded By |
|-----------|---------------|----------|
| `cdisc_cdash` | `{ variable, definition, domain, data_type, permissible_values, sdtm_mapping }` | `scripts/seed_chromadb.py` — NCI FTP Excel ingestion at Phase 0 setup |
| `exemplars` | `{ original_extraction, correction, reviewer_comment, cdash_variable, domain, session_id }` | Written at runtime by `feedback_embed` node after each reviewer decision |
| `protocol_chunks` | `{ text_chunk, page_number, section, study_id, document_id }` | Written at runtime by `pdf_ingest` node on protocol PDF upload |

> **Critical:** `exemplars` is written to during agent execution, not just at startup. ChromaDB `PersistentClient` must handle concurrent writes. Use dedicated path `./data/chromadb`.

---

## 6. LangGraph State Machine — eCRF Agent

### 6.1 AgentState Definition

File: `agents/ecrf/state.py`

| Field | Type | Description |
|-------|------|-------------|
| `study_id` | `str` | Study identifier |
| `document_id` | `str` | Protocol document identifier |
| `protocol_text` | `str` | Full extracted text from protocol PDF |
| `protocol_chunks` | `List[str]` | Chunked text stored in ChromaDB |
| `cdash_context` | `List[Dict]` | RAG-retrieved CDASH variable docs |
| `exemplar_context` | `List[Dict]` | RAG-retrieved feedback exemplars |
| `extracted_fields` | `List[Dict]` | LLM-extracted fields with self-reported confidence |
| `validated_fields` | `List[Dict]` | Fields after ValidationAgent hybrid scoring |
| `pending_review` | `List[Dict]` | Fields with confidence < 0.85 |
| `approved_fields` | `List[Dict]` | Fields cleared for RAVE push |
| `correction_context` | `Optional[str]` | Conversation-style correction prompt for rework loop |
| `rave_ecrf_id` | `Optional[str]` | `new_db_ECRF_id` returned by Mock RAVE |
| `iteration_count` | `int` | Rework loop counter (max 3 before escalation) |
| `session_id` | `str` | Unique session ID for exemplar grouping |
| `error` | `Optional[str]` | Error message if any node fails |

### 6.2 Node Definitions

**Graph flow:**
```
pdf_ingest → rag_retrieval → llm_extraction → validation
    → [conditional] interrupt_for_review → [resume] → approved_fields
    → [conditional] rework → llm_extraction (loop)
    → rave_push → feedback_embed → END
```

#### Node 1 — `pdf_ingest`
- **Input:** `document_id` → reads PDF from filesystem using PyMuPDF
- **Action:** Extracts full text → `state.protocol_text`. Chunks text (800 tokens, 100 overlap), embeds each chunk into `protocol_chunks` ChromaDB collection with `study_id` metadata.
- **Test:** Upload 10-page PDF. Assert `state.protocol_chunks` non-empty and ChromaDB contains matching documents.

#### Node 2 — `rag_retrieval`
- **Input:** `state.protocol_text`, `state.session_id`
- **Action:** Query `cdisc_cdash` for top-10 CDASH variable matches. Query `exemplars` for top-5 correction exemplars matching current domain.
- **Output:** `state.cdash_context`, `state.exemplar_context`
- **Test:** With seeded CDASH collection, assert top-10 results include expected AE, DM, VS domain variables.

#### Node 3 — `llm_extraction`
- **Model:** `llama-3.3-70b-versatile` via Groq
- **Prompt structure:** System role (clinical data manager) → CDASH context → exemplar context (if non-empty) → correction context (if rework) → protocol text → structured JSON output instruction
- **Output format:** `List[{ field_name, cdash_variable, domain, data_type, permissible_values, edit_check, confidence_score: float, reasoning }]`
- **Test:** Mock Groq. Assert response parses to valid JSON list with all required keys.

#### Node 4 — `validation`
- **Checks per field:** (1) CDASH variable exists in ChromaDB, (2) data_type matches CDASH definition, (3) permissible_values non-empty if codelist required, (4) edit_check parseable Python expression
- **Score formula:** `validation_score = checks_passed / 4`. `final_confidence = 0.6 × llm_confidence + 0.4 × validation_score`
- **Routing:** `final_confidence >= 0.85` → `approved_fields`. `< 0.85` → `pending_review`
- **Test:** Inject known-bad field. Assert `final_confidence < 0.85` and field lands in `pending_review`.

#### Node 5 — `interrupt_for_review` *(conditional)*
- **Condition:** `state.pending_review` is non-empty
- **Action:** Calls `interrupt()`. Writes pending items to `review_queue` table with `status=pending`. State checkpointed to PostgreSQL.
- **Resume:** Human decision via `POST /api/ecrf/review/{queue_id}/decision { approved, correction, corrected_field }`
- **Approve path:** Field moves to `state.approved_fields`
- **Reject path:** Builds `correction_context` using conversation-style template. Routes to rework node.
- **Test:** Assert `interrupt()` called when `pending_review` non-empty. Assert `review_queue` row created. Assert `Command` resume updates state correctly.

#### Node 6 — `rework` *(conditional)*
- **Condition:** Entered only after a rejection
- **Action:** Increments `iteration_count`. If `iteration_count > 3` → escalate (write `ESCALATED` status, terminate loop). Otherwise re-invokes `llm_extraction` with `correction_context`.
- **Correction context template:** `"You previously extracted [field_name] as [value] with confidence [score]. The reviewer rejected this because: [rejection_reason]. Please re-extract with this correction in mind: [corrected_field if provided]."`
- **Test:** Simulate 4 consecutive rejections. Assert escalation fires after 3rd rework attempt.

#### Node 7 — `rave_push`
- **Condition:** All fields approved
- **Action:** `POST` to Mock RAVE `:8002/api/rave/import`. Store returned `new_db_ECRF_id` in `state.rave_ecrf_id`. Update `ecrf_specifications` rows with `status=approved`.
- **Test:** Mock RAVE running. Assert 200 response. Assert `ecrf_specifications` rows updated.

#### Node 8 — `feedback_embed`
- **Action:** For every correction made in session: write `feedback_log` row + embed into ChromaDB `exemplars` collection immediately.
- **Embedding document:** `{ original_extraction, correction, reviewer_comment, cdash_variable, domain, session_id }`
- **Test:** After rejection+correction cycle, assert `feedback_log` row exists and ChromaDB `exemplars` has new document with correct metadata.

---

## 7. FastAPI Routes

### Main App (port `:8000`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| `GET` | `/health` | Health check | — | `{ status, version }` |
| `POST` | `/api/ecrf/upload` | Upload protocol PDF, trigger `pdf_ingest` + `rag_retrieval`, return `thread_id` | `multipart: file, study_id` | `{ thread_id, document_id, status }` |
| `POST` | `/api/ecrf/run/{thread_id}` | Invoke `llm_extraction` + `validation`, return counts | — | `{ approved_count, pending_count }` |
| `GET` | `/api/ecrf/status/{thread_id}` | Return current `AgentState` | — | `AgentState JSON` |
| `GET` | `/api/ecrf/review/queue` | Return all pending review items | — | `List[ReviewQueueItem]` |
| `POST` | `/api/ecrf/review/{queue_id}/decision` | Submit human decision | `{ approved, correction, corrected_field }` | `{ status, next_action }` |
| `POST` | `/api/ecrf/push/{thread_id}` | Trigger `rave_push` + `feedback_embed` | — | `{ rave_ecrf_id, status }` |
| `GET` | `/api/ecrf/specs/{study_id}` | Return all eCRF specifications for a study | — | `List[eCRFSpec]` |
| `GET` | `/api/ecrf/feedback/{study_id}` | Return all feedback log entries | — | `List[FeedbackLog]` |

### Mock RAVE (port `:8002`)

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/rave/import` | Accept eCRF spec, return `new_db_ECRF_id` |
| `GET` | `/api/rave/batch-export` | Export all stored specs |

---

## 8. Confidence Scoring Model

| Component | Detail |
|-----------|--------|
| **LLM Self-Report (weight: 0.6)** | Groq Llama 3.3-70B returns `confidence_score: float` (0.0–1.0) in structured JSON. Prompt: "Return confidence based on how clearly the field was stated in the protocol." |
| **Validation Score (weight: 0.4)** | 4 checks: CDASH variable found, data_type matches, permissible_values non-empty if codelist required, edit_check parseable. `validation_score = checks_passed / 4` |
| **Final Formula** | `final_confidence = (0.6 × llm_confidence) + (0.4 × validation_score)` |
| **Auto-approve threshold** | `final_confidence >= 0.85` → auto-approved |
| **Human review threshold** | `final_confidence < 0.85` → `pending_review`, `interrupt()` triggered |
| **Max rework iterations** | 3 attempts before escalation to `ESCALATED` status |

---

## 9. Phase 0 — Infrastructure Tasks

> All Phase 0 tasks must pass before any Phase 1 code is written. Write failing test first, then implement.

| ID | Task | Acceptance Criteria | Test File |
|----|------|--------------------|-----------| 
| P0-01 | Install PostgreSQL 16. Create `dm_agents` database and `dm_user`. | `psql -U dm_user dm_agents` connects. | `test_db_connection.py` |
| P0-02 | Run Alembic migration — create all 12 tables. | `alembic upgrade head` succeeds. All 12 tables visible. | `test_schema.py` |
| P0-03 | Install Redis. Verify Celery Worker connects. | `celery ping` returns `pong`. | `test_celery.py` |
| P0-04 | Install ChromaDB. Init `PersistentClient`. Create 3 collections. | All 3 collections exist by name. | `test_chromadb.py` |
| P0-05 | Download NCI FTP CDASH Excel. Write `scripts/seed_chromadb.py`. Parse and embed all CDASH variables. | Collection has ≥ 500 docs. AE query returns AE domain in top-5. | `test_cdash_seeding.py` |
| P0-06 | FastAPI main app with `GET /health`. | Returns `{ status: 'ok', version: '1.0' }`. | `test_health.py` |
| P0-07 | Mock RAVE microservice on `:8002` with both endpoints. | `POST /api/rave/import` returns 200 with valid UUID. | `test_rave_mock.py` |
| P0-08 | Install Groq client. Write validation test. | Groq call returns valid completion. | `test_groq_connection.py` |
| P0-09 | Streamlit multi-page skeleton. `api_client.py`. Stub `pages/1_eCRF_Design.py`. | Streamlit starts. Navigation shows eCRF Design. | Manual verification |
| P0-10 | `scripts/generate_apex301.py` — Synthea base + 147 anomaly injection → `data/apex301.csv`. | 200 rows, 8 unique sites, ≥ 147 anomaly flags. | `test_apex301.py` |

---

## 10. Phase 1 — eCRF Agent Tasks

### 10.1 State & Graph Skeleton

| ID | Task | Acceptance Criteria | Test File |
|----|------|--------------------|-----------| 
| P1-01 | `AgentState` TypedDict — all 16 fields. | Instantiates without error. All fields accessible with correct type hints. | `test_state.py` |
| P1-02 | LangGraph `StateGraph` skeleton — all 8 node stubs, wired edges, graph compiles. | `graph.compile()` succeeds. All 8 nodes present. | `test_graph_structure.py` |
| P1-03 | PostgreSQL checkpointer — state persists and resumes across process restarts. | `graph.get_state(thread_id)` returns correct state after restart. | `test_checkpointer.py` |

### 10.2 Node Implementations

| ID | Task | Acceptance Criteria | Test File |
|----|------|--------------------|-----------| 
| P1-04 | `pdf_ingest` node — PyMuPDF extraction, 800-token chunking, ChromaDB embed. | Upload 10-page PDF. ≥ 5 chunks in `protocol_chunks`. | `test_pdf_ingest.py` |
| P1-05 | `rag_retrieval` node — CDASH top-10, exemplar top-5, populate state. | DM domain variables in top-3 for "demographics" query. Exemplars empty for fresh session. | `test_rag_retrieval.py` |
| P1-06 | `llm_extraction` node — Groq call, structured JSON parse. | Mock Groq returns valid JSON. All required keys present including `confidence_score` float. | `test_llm_extraction.py` |
| P1-07 | `validation` node — 4-check scoring, hybrid formula, routing split. | Wrong data_type field gets `final_confidence < 0.85` and lands in `pending_review`. | `test_validation.py` |
| P1-08 | `interrupt_for_review` node — `interrupt()`, write to `review_queue`, checkpoint. | `interrupt()` called when `pending_review` non-empty. `review_queue` row created. | `test_interrupt.py` |
| P1-09 | Human review resume — FastAPI decision endpoint, `Command` resume, both paths. | Approve: field in `approved_fields`. Reject: `correction_context` built correctly. | `test_review_resume.py` |
| P1-10 | `rework` node — iteration counter, escalation at >3. | 4 consecutive rejections triggers escalation. `review_queue` status = `ESCALATED`. | `test_rework.py` |
| P1-11 | `rave_push` node — HTTP POST to Mock RAVE, store `rave_ecrf_id`, update DB. | 200 from Mock RAVE. `state.rave_ecrf_id` is valid UUID. DB rows updated. | `test_rave_push.py` |
| P1-12 | `feedback_embed` node — `feedback_log` DB row + ChromaDB `exemplars` embed. | After correction: `feedback_log` row exists. `exemplars` collection has new doc with correct metadata. | `test_feedback_embed.py` |

### 10.3 FastAPI Routes

| ID | Task | Acceptance Criteria | Test File |
|----|------|--------------------|-----------| 
| P1-13 | `POST /api/ecrf/upload` — PDF multipart, `protocol_documents` row, trigger nodes, return `thread_id`. | Upload returns 200 with `thread_id` and `document_id`. | `test_upload.py` |
| P1-14 | `POST /api/ecrf/run/{thread_id}` — invoke extraction + validation, return counts. | Response counts match state lengths. | `test_run.py` |
| P1-15 | `GET /api/ecrf/review/queue` — return pending review items. | Returns pending items. Empty list handled. | `test_review_queue.py` |
| P1-16 | `POST /api/ecrf/review/{queue_id}/decision` — resume graph via `Command`. | Both approve and reject paths work end-to-end. | `test_decision.py` |
| P1-17 | `POST /api/ecrf/push/{thread_id}` — trigger `rave_push` + `feedback_embed`. | `rave_ecrf_id` returned. `feedback_log` populated if corrections made. | `test_push.py` |

### 10.4 Streamlit Pages

| ID | Task | Acceptance Criteria | Verification |
|----|------|--------------------|-----------| 
| P1-18 | `pages/1_eCRF_Design.py` — file uploader, upload button, display `thread_id`. | Upload triggers API call. `thread_id` displayed. | Manual |
| P1-19 | "Run Extraction" button — calls API, displays approved/pending counts. | Counts display with correct colour indicators. | Manual |
| P1-20 | Review Queue panel — list pending items, Approve/Reject buttons. | Both buttons call decision API. Queue updates on submit. | Manual |
| P1-21 | "Push to RAVE" button — calls push API, displays `rave_ecrf_id`. | `rave_ecrf_id` displayed on success. | Manual |
| P1-22 | Feedback Log panel — display corrections table for `study_id`. | Before/after table renders. Empty state handled. | Manual |

---

## 11. Done Definition — eCRF Agent

The eCRF agent is **DONE** when all four gates pass simultaneously:

| # | Gate | Verification |
|---|------|-------------|
| 1 | **Happy Path E2E** | Upload APEX-301 PDF → extraction → auto-approve high-confidence fields → review queue catches low-confidence → human approves → spec pushed to Mock RAVE → `rave_ecrf_id` stored. All steps complete without error. |
| 2 | **Rework Loop** | Inject deliberate low-confidence extraction. Human rejects with correction reason. Conversation-style context built correctly. Re-extraction runs. Different output produced. Human approves second attempt. Graph completes. |
| 3 | **TDD Coverage** | `pytest tests/` runs with 0 failures. All 22 Phase 0 + Phase 1 test files pass. Coverage ≥ 80% for `agents/` and `backend/`. |
| 4 | **Feedback RAG Loop** | Run extraction on Protocol A. Make one correction. Embed into `exemplars`. Run extraction on Protocol B (same domain). Assert `exemplar_context` is non-empty during B's `rag_retrieval`. Assert B's extraction output observably differs from A's pre-correction output on the same field type. |

---

## 12. Environment Variables

```env
GROQ_API_KEY=gsk_...
DATABASE_URL=postgresql://dm_user:pass@localhost:5432/dm_agents
REDIS_URL=redis://localhost:6379/0
CHROMADB_PATH=./data/chromadb
RAVE_MOCK_URL=http://localhost:8002
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
RAVE_MOCK_PORT=8002
UPLOAD_DIR=./data/uploads
APEX301_DATA_PATH=./data/apex301.csv
CHROMA_CDASH_COLLECTION=cdisc_cdash
CHROMA_EXEMPLAR_COLLECTION=exemplars
CHROMA_PROTOCOL_COLLECTION=protocol_chunks
CONFIDENCE_THRESHOLD=0.85
MAX_REWORK_ITERATIONS=3
LLM_EXTRACTION_MODEL=llama-3.3-70b-versatile
LLM_FAST_MODEL=llama-3.1-8b-instant
```
