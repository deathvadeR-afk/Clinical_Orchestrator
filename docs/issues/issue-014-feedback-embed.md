# issue-014 — `feedback_embed` Node & Active RAG Feedback Loop

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-013, issue-011

## Description

Implement the `feedback_embed` node: for every correction made during the session, write a `feedback_log` DB row and immediately embed the correction into the ChromaDB `exemplars` collection. This is what makes the eCRF agent self-improving within a session — not just an audit log. The slice is complete when a single rejection+correction cycle produces both a DB row and a retrievable ChromaDB document, and a subsequent `rag_retrieval` call in the same session returns that exemplar.

## Acceptance Criteria

- [ ] `feedback_embed` node runs after `rave_push` as the final node in the graph
- [ ] For each item in `state.approved_fields` that has a `correction_context` (i.e. was rejected then corrected):
  - Write `feedback_log` row: `agent_type="ecrf"`, `study_id`, `original_extraction` (original field dict before correction), `correction` (corrected field dict), `session_id`, `created_at=now()`
  - Embed document into ChromaDB `exemplars` collection: `{ "original_extraction": str, "correction": str, "reviewer_comment": str, "cdash_variable": str, "domain": str, "session_id": str }`, with `session_id` as metadata filter key
  - Update `feedback_log` row `embedded_at=now()` after successful ChromaDB write
- [ ] If no corrections were made in the session (all fields auto-approved), node completes silently with no DB writes
- [ ] `pytest tests/test_feedback_embed.py` passes all cases

## Test

```
tests/test_feedback_embed.py
  - test_feedback_log_row_created_after_correction
  - test_exemplar_embedded_in_chromadb
  - test_exemplar_metadata_contains_session_id_and_domain
  - test_embedded_at_set_after_chromadb_write
  - test_no_writes_when_no_corrections_made
  - test_exemplar_retrievable_by_subsequent_rag_retrieval_call
```

## Out of Scope

- Exemplar retrieval weighting (already handled in `rag_retrieval` node, issue-008)
- Feedback log Streamlit UI (issue-022)
