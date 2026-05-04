# issue-018 — Streamlit: Review Queue Panel

**Tag:** [HUMAN]  
**Status:** needs-triage  
**Blocked by:** issue-017, issue-016

## Description

Build the human review panel in the eCRF Design page. This is the critical `[HUMAN]` slice — it requires the reviewer to be present to approve or reject fields. The panel polls the review queue, displays each pending field with its confidence score, and submits approve/reject decisions to the FastAPI decision endpoint. This slice closes the human-in-the-loop cycle visible to the user.

## Acceptance Criteria

- [ ] `frontend/api_client.py` adds: `get_review_queue(study_id, status="pending") -> List[dict]`, `submit_decision(queue_id, approved, correction, corrected_field) -> dict`
- [ ] Review Queue section renders below extraction metrics (visible only when `pending_count > 0`):
  - Header: "Review Queue (N pending)"
  - For each pending item, a card showing: `field_name`, `cdash_variable`, extracted `value`, `final_confidence` as a progress bar, `reasoning` in an expander
  - "✅ Approve" button — calls `api_client.submit_decision(queue_id, approved=True)`
  - "❌ Reject" button — expands a `st.text_area` for rejection reason + optional corrected value field, then "Submit Rejection" calls `api_client.submit_decision(queue_id, approved=False, correction=reason)`
  - On decision submit: removes item from queue display, shows success toast
- [ ] Queue auto-refreshes on each decision (re-fetches from API)
- [ ] Empty queue state displays: "✅ All fields reviewed"

## Verification

**Manual — requires human presence:**
1. After running extraction with low-confidence fields present, review queue displays items.
2. Approve one field — disappears from queue, count decrements.
3. Reject one field with reason — disappears, rework triggered.
4. Verify queue reaches empty state and message shown.

## Out of Scope

- Rework loop visibility (handled internally by graph)
- Escalation display (issue-021)
