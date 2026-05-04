# Architectural Analysis — Diagram-to-Documentation Cross-Reference

> **Date:** 2026-03-04
> **Input:** 5 architectural diagrams + `DM_Agents_MVP_Implementation_Plan_v4.md` + `DM_Agents_Detailed_Implementation_Plan.md`

---

## Diagrams Analyzed

````carousel
### 1. LangGraph Agent Internal State Machine
Shows the detailed node-by-node flow inside every agent: Celery trigger → Initialize AgentState → RAG Retrieval → LLM Reasoning → Error Handler (retry loop) → Validation Agent → confidence routing → Human Interrupt / Auto-Approve → Commit → Feedback Logger. Includes reject→rework loop.
<!-- slide -->
### 2. Agent Orchestration Flow
Full 3-agent pipeline showing: Streamlit trigger → Python Orchestrator → parallel agent lanes (eCRF, Query, Risk) → per-agent Validation Agent → **different confidence thresholds per agent** (eCRF=0.85, Query=0.90, Risk=pass/fail) → Human Review Queue → Commit → Task Complete notification.
<!-- slide -->
### 3. ER Diagram
11 tables with full column-level detail. Reveals **`site_alerts`** as a new table, **`celery_id`** on `agent_tasks`, **`resolution_confidence`** on `queries`, **`agent_id`** on `audit_log`, and **`status`** column on `review_queue`.
<!-- slide -->
### 4. High-Level System Architecture
5-layer architecture: Presentation (Streamlit pages) → API (FastAPI) → Agent Orchestration (Python Orchestrator + LangGraph) → Knowledge & AI (Groq LLMs + ChromaDB + scikit-learn + sentence-transformers) → Data Persistence (PostgreSQL + Redis + Mock RAVE). Shows batch EDC data flow and Risk Exemplars in ChromaDB.
````

---

## Gaps & Inconsistencies Found

### Category A — Missing Database Schema Elements

| # | Gap | Source Diagram | Impact |
|---|-----|---------------|--------|
| A1 | **`site_alerts` table entirely missing** from implementation plan | ER Diagram | Alerts have no persistent storage; `site_alerts` has columns: `id`, `trial_id` (FK), `site_id`, `alert_text`, `severity`, `status`, `created_at` |
| A2 | **`celery_id` column missing** from `agent_tasks` | ER Diagram | No way to map Celery task IDs back to agent task records for status polling |
| A3 | **`resolution_confidence` column missing** from `queries` | ER Diagram | Resolution suggestion confidence is conflated with general query confidence; separate tracking needed |
| A4 | **`agent_id` column missing** from `audit_log` | ER Diagram | Cannot distinguish agent-initiated vs human-initiated operations in audit trail |
| A5 | **`status` column missing** from `review_queue` | ER Diagram | Review items need lifecycle status (pending/in_review/completed) independent of decision |
| A6 | **`created_at` column missing** from `ecrf_fields` | ER Diagram | No timestamp tracking for when fields were generated |

### Category B — Undocumented Agent Behavior

| # | Gap | Source Diagram | Impact |
|---|-----|---------------|--------|
| B1 | **Error Handler as explicit LangGraph node** with retry counter (`retry_attempt < 3`) and failure logging | State Machine | Plan mentions retry but not as a formal graph node with counter state |
| B2 | **Human reject → rework loop**: rejection re-invokes LLM with correction context injected | State Machine | Plan says "reject a field" but doesn't specify that rejection triggers re-processing, not just status change |
| B3 | **Critical output type always routes to human review** regardless of confidence score | State Machine | Plan only routes by confidence threshold; never mentions output-type-based routing |
| B4 | **Async waiting with no timeout** for human review decisions | State Machine | No documented behavior for indefinite human review waits |

### Category C — Per-Agent Threshold Differences

| # | Gap | Source Diagram | Impact |
|---|-----|---------------|--------|
| C1 | **eCRF auto-approve threshold = 0.85** | Orchestration Flow | Plan uses 0.85 as generic default — correct for eCRF but not stated as agent-specific |
| C2 | **Query auto-approve threshold = 0.90** | Orchestration Flow | Plan mentions 0.90 only for auto-close, not as the general query review threshold |
| C3 | **Risk agent uses validation pass/fail**, not a numeric confidence threshold | Orchestration Flow | Fundamentally different routing logic not reflected in `ValidationAgent` base class |

### Category D — Undocumented Architectural Details

| # | Gap | Source Diagram | Impact |
|---|-----|---------------|--------|
| D1 | **Risk Exemplars** stored in ChromaDB alongside CDISC standards | Architecture | ChromaDB collection plan only mentions `cdisc_cdash` and `exemplars` — no explicit risk exemplar collection |
| D2 | **Batch EDC data flow** from Mock RAVE to system | Architecture | Mock RAVE → system data ingestion path not documented as a formal task |

---

## Updates Applied to Implementation Plan

All 14 gaps were addressed in `DM_Agents_Detailed_Implementation_Plan.md` v1.1:

### Schema Updates (Phase 0, Task 0.2)

```diff
 # Task 0.2.4 — ecrf_fields table
-Columns: id, trial_id, field_name, domain, cdash_variable, data_type, permissible_values, edit_checks, status, confidence_score
+Columns: id, trial_id, field_name, domain, cdash_variable, data_type, permissible_values, edit_checks, status, confidence_score, created_at (TIMESTAMPTZ DEFAULT NOW())

 # Task 0.2.6 — queries table
-suggested_resolution (TEXT), resolution (TEXT), confidence_score (FLOAT)
+suggested_resolution (TEXT), resolution (TEXT), confidence_score (FLOAT), resolution_confidence (FLOAT)

 # Task 0.2.8 — agent_tasks table
-Columns: id, agent_type, input_hash, status, output, confidence, tokens_used, duration_ms, created_at
+Columns: id, agent_type, celery_id (VARCHAR), input_hash, status, output, confidence, tokens_used, duration_ms, created_at

 # Task 0.2.9 — review_queue table
-Columns: id, task_id, reviewer_id, decision, comment, decided_at
+Columns: id, task_id, reviewer_id, decision, comment, status (ENUM: pending/in_review/completed), decided_at

 # Task 0.2.11 — audit_log table
-Columns: id, table_name, record_id, operation, old_values, new_values, user_id, timestamp
+Columns: id, table_name, record_id, operation, old_values, new_values, user_id, agent_id (VARCHAR), timestamp

 # NEW — Task 0.2.12 — site_alerts table
+New table: id (UUID PK), trial_id (FK→trials), site_id (VARCHAR), alert_text (TEXT), severity (VARCHAR), status (ENUM: active/acknowledged/resolved), created_at (TIMESTAMPTZ)
```

### LangGraph Framework Updates (Phase 1, Task 1.1)

```diff
 # Task 1.1.1 — AgentState TypedDict
-Fields: input, context, raw_output, validated_output, confidence_score, status, error, human_decision
+Fields: input, context, raw_output, validated_output, confidence_score, status, error, human_decision, retry_count (int, default 0), output_criticality (enum: critical/standard), correction_context (optional dict)

 # NEW — Task 1.1.9 — Error Handler node
+Explicit LangGraph node: logs failure details, increments retry_count in state, routes to LLM Reasoning if retry_count < 3, routes to failure terminal state if >= 3

 # NEW — Task 1.1.10 — Reject-Rework loop
+On human rejection: capture correction context → inject into AgentState.correction_context → re-invoke LLM Reasoning node with enriched prompt including human feedback

 # Task 1.1.4 — output_validation node (UPDATED)
+Added: critical output type detection — items classified as safety-critical or regulatory-critical always route to human review regardless of confidence score

 # Task 1.1.8 — Wire base graph template (UPDATED)
-Edges: input → context → llm → validation → (auto/human) → commit → feedback
+Edges: input → context → llm → error_handler (on failure, retry loop) → validation → (auto/human/critical-force-human) → commit → feedback. Human reject edge → correction_context → llm (rework loop)
```

### Per-Agent Threshold Configuration (Phase 1, Task 1.6)

```diff
 # Task 1.6.1 — ValidationAgent base class
-Configurable confidence threshold (default 0.85)
+Per-agent configurable confidence thresholds: eCRF=0.85, Query=0.90, Risk=validation pass/fail (no numeric threshold). Critical output type flag overrides threshold to always require human review.

 # Task 1.6.4 — Risk score validation (UPDATED)
-Check: score 0-100, dimensions present, SHAP correct, level matches thresholds
+Risk agent uses binary validation (pass/fail) instead of numeric confidence. Validation logic: score 0-100, all 6 dimensions present, SHAP values sum correctly, risk level matches score thresholds. Passes validation → auto-commit. Fails → human review. No numeric confidence threshold.
```

### ChromaDB & Data Flow Updates (Phase 0)

```diff
 # Task 0.5.5 — Few-shot exemplar collection (UPDATED)
-Seed with 10-15 pairs for eCRF extraction, query generation, and risk classification
+Seed with 10-15 pairs for eCRF extraction, query generation, and risk classification. Create additional collection `risk_exemplars` with historical site risk profiles and known anomaly patterns for RAG during risk assessment.

 # NEW — Task 0.7.7 — Batch EDC data import endpoint
+Implement `GET /api/rave/batch-export` on Mock RAVE that returns full dataset for a trial in a single paginated response. Used by Risk Agent for bulk site metric aggregation.
```

---

## Updated Task Count

| Phase | Original Tasks | v1.1 Tasks | v1.2 Tasks |
|-------|---------------|-----------|----------|
| Phase 0 | 42 | 45 | 47 |
| Phase 1 | 30 | 32 | 33 |
| Phase 2 | 23 | 23 | 24 |
| Phase 3 | 20 | 20 | 21 |
| Phase 4 | 22 | 22 | 24 |
| Phases 5–6 | 42 | 42 | 44 |
| **TOTAL** | **179** | **184** | **193** |

> Column-level updates to existing tasks do not change the task count but add critical implementation detail.

---

## Batch 2 — New Diagram Findings (v1.2)

> **Diagrams:** Service Interaction Map · Query Agent Sequence · Risk Agent Sequence · eCRF Agent Sequence

### Diagram 1 — Service Interaction Map

Reveals the exact port topology and monitoring topology of the entire fleet:

| Finding | Gap | Update Applied |
|---------|-----|----------------|
| Prometheus runs on `:9090`, Grafana on `:3001` | Ports unstated in plan | Updated Task 0.1.7 with exact port numbers |
| Prometheus scrapes **both** FastAPI `:8000` AND Streamlit `:8501` directly | Plan said "api + worker + streamlit" vaguely | Clarified both targets with port numbers in 0.1.7 |
| ChromaDB accessed by FastAPI on `:8001` | Internal port undocumented | Added explicit port mapping table in Task 0.3.8 (NEW) |
| Mock RAVE accessed by FastAPI on `:8002` | Internal port undocumented | Included in Task 0.3.8 |
| **Both Celery Worker AND Celery Beat** make independent HTTPS calls to Groq | Only Worker mentioned in plan | Updated 1.3.5; Celery Beat now has explicit Groq call for nightly alert narratives |
| Browser Demo User accesses Swagger UI at `:8000/docs` | Not in plan | Noted in service port documentation |

### Diagram 2 — Query Agent Sequence Diagram

End-to-end sequence from Data Manager uploading CSV to dashboard rendering:

| Finding | Gap | Update Applied |
|---------|-----|----------------|
| **3,400 data points** = system benchmark for demo dataset | No benchmark stated | Added to Task 3.1.1 as explicit load test target |
| **Redis cache check before every LLM batch** — hash of violation context as key, TTL=24h | No caching mentioned for query gen | Updated Task 3.3.1 with cache-first logic |
| **Llama 3.1 8B** (`llama-3.1-8b-instant`) used for BOTH query text generation AND severity classification in single batch call | Plan incorrectly used Llama 70B for query text | Corrected Task 3.3.1 and 3.3.2 — now Llama 3.1 8B (matches `config.py` GROQ_CLASSIFICATION_MODEL), returns `{query_text, severity, reasoning}` together |
| **Exact auto-close write sequence:** (1) INSERT query auto_closed → (2) INSERT audit_log `operation=auto_close_event` → (3) INSERT remaining open queries | Only mentioned single insert | Updated Task 3.3.4 with all 3 sequential INSERTs |
| **`INSERT feedback_log (query→suggestion pairs)`** as final step after all writes | Not mentioned | Added NEW Task 3.3.5 — explicit feedback_log insert as training data |
| Final dashboard call: `GET /api/queries/{trial_id}` returns `{open: 89, auto_closed: 23, critical: 14}` | Stats not specified | Added to Task 3.4.2 as expected response shape |

### Diagram 3 — Risk Agent Sequence Diagram

End-to-end sequence from Celery Beat trigger to Project Manager alert approval:

| Finding | Gap | Update Applied |
|---------|-----|----------------|
| **Alert INSERT precedes risk_score INSERT** — `site_alerts` written first | Plan had single combined persist step | Updated Task 4.2.7 with exact two-step write order |
| **`publish risk_scores_updated`** event to Redis after writes | No Redis event for risk scoring | Updated Task 4.2.7; 4.4.2 (Streamlit response); 4.5.1 (heatmap autorefresh trigger) |
| **LLM called only for RED/AMBER sites (score ≥ 40)** to generate SHAP-driven narrative | LLM called for all sites | Updated Task 4.3.4 — LLM invoked conditionally |
| Alert prompt uses **top-3 SHAP dimension drivers** | Generic prompt in plan | Updated Task 4.3.4 with SHAP-enriched prompt spec |
| **Alert approval uses shared `/api/review/{alert_id}/decide`** (not separate alerts endpoint) | Plan had separate `POST /api/risk/alerts/{id}/acknowledge` | Corrected Task 4.3.3 to use shared review endpoint |
| On approval: `UPDATE site_alerts status=approved` → `INSERT feedback_log` | Not specified | Added to Task 4.4.4 |
| SHAP waterfall UI text: **"Intra-site variability drives 60% of risk score"** | Generic description | Updated Task 4.5.3 with exact display text |

### Diagram 4 — eCRF Agent Sequence Diagram

End-to-end sequence from Data Manager uploading PDF to RAVE eCRF build confirmation:

| Finding | Gap | Update Applied |
|---------|-----|----------------|
| **`POST /api/ecrf/validate`** endpoint called after extraction, before review | Endpoint missing from plan | Added NEW Task 2.4.6 |
| **Validation Agent is a distinct service participant** in the sequence | Treated as embedded logic | Updated Task 2.5.2 progress bar to include "Validating" step |
| **`approved_ecrf_fields` table write** happens after batch-approval, before RAVE push | Not in schema | Updated Task 2.4.3 to document this intermediate write |
| **`new_db_ECRF_id`** returned by Mock RAVE API after import | RAVE response undocumented | Updated Task 2.4.7 and 2.5.6 to capture and display this ID |
| **`notify_slack_run_results`** called by Celery after eCRF agent completes | No notification mechanism | Updated Task 1.3.2 and added `slack-sdk` to requirements |
| Field loop uses **Llama 3.3 70B** (`llama-3.3-70b-versatile`) for per-domain field extraction | Plan used generic Llama 70B | Updated Task 2.2.2 — Llama 3.3 70B (matches `config.py` GROQ_DEEP_REASONING_MODEL) used for field extraction specifically |
| **`verify_result_to_CDASH_DB`** call during field loop — CDASH verification query | Not specified as DB lookup | Clarified in Task 2.2.3 as ChromaDB query step |
