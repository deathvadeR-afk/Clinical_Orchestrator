# issue-019 — Streamlit: RAVE Push Button & Feedback Log Panel

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-018

## Description

Add the final two UI components to the eCRF Design page: the "Push to RAVE" button that delivers the approved spec to the Mock RAVE microservice, and the Feedback Log panel that surfaces every correction made in the session. Together these complete the full eCRF agent user journey in one page. The slice is done when a user can see `rave_ecrf_id` displayed after pushing and all corrections tabulated below.

## Acceptance Criteria

- [ ] `frontend/api_client.py` adds: `push_to_rave(thread_id) -> dict`, `get_feedback_log(study_id) -> List[dict]`

- [ ] "Push to RAVE" button:
  - Only enabled when review queue is empty (all fields resolved)
  - Calls `api_client.push_to_rave(thread_id)`
  - On success: displays `rave_ecrf_id` in a `st.success` box with copy-to-clipboard option
  - On error: displays `st.error` with raw error message

- [ ] Feedback Log panel (renders after push completes):
  - Header: "Session Feedback Log"
  - `st.dataframe` with columns: `Field Name`, `Original Value`, `Corrected Value`, `Reviewer Comment`, `Embedded At`
  - If no corrections: displays "No corrections made in this session — all fields auto-approved."
  - Calls `api_client.get_feedback_log(study_id)`

## Verification

Manual:
1. After review queue is empty, "Push to RAVE" button is enabled.
2. Click push — `rave_ecrf_id` UUID displayed.
3. Feedback Log panel appears with correct before/after values for any corrections made.
4. Empty state message shown if no corrections were made.

## Out of Scope

- Escalated items display (issue-021)
