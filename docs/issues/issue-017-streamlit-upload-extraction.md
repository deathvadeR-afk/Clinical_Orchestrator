# issue-017 — Streamlit: Protocol Upload & Extraction Run

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-015

## Description

Build the first interactive section of the eCRF Design Streamlit page: protocol PDF upload and extraction run. This is the entry point of the user-facing experience. The page calls `api_client.py` for all HTTP interactions — no direct DB or agent imports. The slice is complete when a user can upload a real PDF, trigger extraction, and see the approved/pending field counts displayed on screen.

## Acceptance Criteria

- [ ] `frontend/api_client.py` has functions: `upload_protocol(file, study_id) -> dict`, `run_extraction(thread_id) -> dict`, `get_status(thread_id) -> dict`
- [ ] `frontend/pages/1_eCRF_Design.py` renders:
  - `st.file_uploader` accepting PDF only
  - `st.text_input` for `study_id`
  - "Upload & Process" button — calls `api_client.upload_protocol()`, stores returned `thread_id` in `st.session_state`
  - Status spinner during upload
  - On success: displays `thread_id` and `document_id` in a success box
  - "Run Extraction" button (disabled until upload complete) — calls `api_client.run_extraction(thread_id)`
  - On extraction complete: displays approved count in green `st.metric` and pending count in amber `st.metric`
- [ ] Empty/error states handled: no file selected, API error returns 4xx/5xx — display `st.error` with message
- [ ] `st.session_state` persists `thread_id` across reruns within the same session

## Verification

Manual: Upload APEX-301 protocol PDF with `study_id="APEX-301"`. Assert `thread_id` displayed. Click "Run Extraction". Assert approved/pending counts appear.

## Out of Scope

- Review queue panel (issue-018)
- RAVE push button (issue-019)
- Feedback log panel (issue-020) [HUMAN]

---

> **[HUMAN] gate after this issue:** Before building issue-018, manually verify the upload → run flow end-to-end with the real APEX-301 protocol PDF. Confirm counts are plausible.
