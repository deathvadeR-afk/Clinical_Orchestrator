# issue-012 — `rework` Node & Escalation Logic

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-011

## Description

Implement the `rework` node: increment the iteration counter, check against the escalation threshold (max 3), and either re-route to `llm_extraction` with the correction context or escalate the item in `review_queue`. This node closes the rejection loop — without it, a rejected field has nowhere to go. The slice is complete when 3 consecutive rejections are handled gracefully and the 4th triggers escalation with a correct DB status update.

## Acceptance Criteria

- [ ] `rework` node increments `state.iteration_count` on every entry
- [ ] If `state.iteration_count <= 3`: routes back to `llm_extraction` node (correction_context already set by issue-011 reject path)
- [ ] If `state.iteration_count > 3`: marks item in `review_queue` with `status="ESCALATED"`, sets `state.error = "Max rework iterations reached. Manual resolution required."`, terminates loop (routes to `rave_push` for remaining approved fields only, or to END if no approved fields)
- [ ] `state.iteration_count` resets to `0` on a new session (initial `AgentState`)
- [ ] `pytest tests/test_rework.py` passes all cases including escalation

## Test

```
tests/test_rework.py
  - test_iteration_count_increments_on_rework
  - test_routes_back_to_llm_extraction_under_threshold
  - test_escalation_fires_at_iteration_4
  - test_review_queue_status_set_to_escalated
  - test_error_message_set_on_escalation
  - test_remaining_approved_fields_still_pushed_after_escalation
```

## Out of Scope

- Correction context construction (issue-011)
- `llm_extraction` re-run logic (issue-009 already handles `correction_context` injection)
