# issue-011 — `interrupt_for_review` Node & Human Decision Endpoint

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-010, issue-002, issue-007

## Description

Implement the human-in-the-loop checkpoint: the `interrupt_for_review` node calls LangGraph's native `interrupt()`, writes all pending fields to the `review_queue` table, and pauses the graph. The FastAPI decision endpoint resumes the graph via `Command` injection. Both the approve path (field moves to `approved_fields`) and reject path (correction context built, rework triggered) must be verified. The slice is complete when a paused graph can be resumed by an HTTP call and the correct state transition occurs.

## Acceptance Criteria

### `interrupt_for_review` node
- [ ] Only triggered when `state.pending_review` is non-empty (conditional edge from `validation`)
- [ ] Calls `interrupt(state.pending_review)` — graph pauses
- [ ] Before calling interrupt, writes each pending field to `review_queue` table with: `agent_type="ecrf"`, `item_data=field_dict`, `confidence_score=final_confidence`, `status="pending"`, `study_id`, `session_id`
- [ ] State checkpointed by PostgreSQL checkpointer at this point

### `POST /api/ecrf/review/{queue_id}/decision`
- [ ] Accepts `{ "approved": bool, "correction": Optional[str], "corrected_field": Optional[dict] }`
- [ ] Loads `AgentState` from PostgreSQL checkpointer using `thread_id` (retrieved from `review_queue` row)
- [ ] **Approve path:** moves field from `pending_review` to `approved_fields`, updates `review_queue` row to `status="approved"`, resumes graph via `Command(resume={"decision": "approved"})`
- [ ] **Reject path:** builds `correction_context` string: `"You previously extracted {field_name} as {value} with confidence {score}. The reviewer rejected this because: {correction}. Re-extract with this correction in mind: {corrected_field if provided}."`, sets `state.correction_context`, updates `review_queue` row to `status="rejected"`, resumes graph routing to `rework` node

### Tests
- [ ] `pytest tests/test_interrupt.py` — mock `interrupt()`, assert `review_queue` rows created with correct fields
- [ ] `pytest tests/test_review_resume.py` — integration test: approve path asserts field in `approved_fields`; reject path asserts `correction_context` matches template

## Test

```
tests/test_interrupt.py
  - test_interrupt_called_when_pending_review_nonempty
  - test_interrupt_not_called_when_pending_review_empty
  - test_review_queue_rows_created_on_interrupt

tests/test_review_resume.py
  - test_approve_moves_field_to_approved_fields
  - test_reject_builds_correction_context_correctly
  - test_correction_context_contains_field_name_and_reason
  - test_queue_status_updated_on_decision
```

## Out of Scope

- Rework node implementation (issue-012)
- `GET /api/ecrf/review/queue` list endpoint (issue-017)
