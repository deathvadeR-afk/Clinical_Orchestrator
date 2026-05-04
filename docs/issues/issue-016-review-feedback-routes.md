# issue-016 — FastAPI Routes: Review Queue & Feedback Log

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-011, issue-014

## Description

Add the two remaining FastAPI routes: the review queue list endpoint (used by Streamlit to render pending items) and the feedback log endpoint (used by Streamlit to render the audit/improvement trail). Both are read-focused routes that surface data written by the agent nodes. The slice is complete when both endpoints return correctly shaped responses under all conditions including empty state.

## Acceptance Criteria

- [ ] `GET /api/ecrf/review/queue`
  - Accepts optional `study_id` and `status` query params for filtering
  - Queries `review_queue` table, returns `List[ReviewQueueItem]`
  - Returns empty list `[]` when queue is empty (no 404)
  - `ReviewQueueItem` Pydantic schema: `{ id, agent_type, item_data, confidence_score, status, created_at, rejection_reason }`

- [ ] `GET /api/ecrf/feedback/{study_id}`
  - Queries `feedback_log` table filtered by `study_id`
  - Returns `List[FeedbackLogItem]`
  - Returns empty list when no corrections made
  - `FeedbackLogItem` Pydantic schema: `{ id, original_extraction, correction, session_id, created_at, embedded_at }`

- [ ] All Pydantic schemas defined in `shared/schemas/ecrf.py`
- [ ] `pytest tests/test_review_feedback_routes.py` passes

## Test

```
tests/test_review_feedback_routes.py
  - test_review_queue_returns_empty_list_when_empty
  - test_review_queue_returns_pending_items
  - test_review_queue_filterable_by_status
  - test_feedback_log_returns_empty_list_when_no_corrections
  - test_feedback_log_returns_corrections_for_study
```

## Out of Scope

- Decision submission endpoint (issue-011)
- Streamlit rendering of these endpoints (issues 020, 022)
