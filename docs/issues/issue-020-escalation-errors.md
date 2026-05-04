# issue-020 — Escalation Visibility & System Error Handling

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-012, issue-019

## Description

Surface escalated items and system errors in both the FastAPI layer and Streamlit. Currently if a field hits the 3-rework escalation limit, it silently exits the loop — the reviewer has no way to know. This slice adds: an `ESCALATED` filter on the review queue endpoint, an escalation banner in Streamlit, and graceful error rendering for `state.error` values. The slice is complete when an escalated field is visibly flagged and distinguishable from pending or approved fields.

## Acceptance Criteria

- [ ] `GET /api/ecrf/review/queue?status=ESCALATED` returns escalated items correctly
- [ ] Streamlit renders an "⚠️ Escalated Items" section below the main review queue when any items have `status=ESCALATED`:
  - Shows each escalated field with: `field_name`, `confidence_score`, `rejection_reason`, number of rework attempts
  - Static display only — no approve/reject buttons (manual resolution required)
  - Banner: "These fields require manual resolution. The eCRF spec will be pushed without them."
- [ ] If `state.error` is non-None after any API call, `st.error(state.error)` is displayed at top of page
- [ ] `pytest tests/test_escalation_routes.py` — assert escalation filter on queue endpoint works

## Test

```
tests/test_escalation_routes.py
  - test_queue_filtered_by_escalated_status
  - test_escalated_items_excluded_from_pending_count
```

## Verification

Manual: Trigger 4 consecutive rejections on a field. Assert escalation banner appears. Assert "Push to RAVE" button is still enabled (pushes remaining approved fields).

## Out of Scope

- Email/notification on escalation (post-MVP)
