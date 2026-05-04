# issue-013 — `rave_push` Node & `ecrf_specifications` Persistence

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-011, issue-005, issue-002

## Description

Implement the `rave_push` node: collect all approved fields, POST them to the Mock RAVE microservice on `:8002`, store the returned `new_db_ECRF_id` in `state.rave_ecrf_id`, and persist all approved fields as rows in the `ecrf_specifications` table with `status="approved"` and the RAVE ID attached. This is the terminal delivery step — the eCRF spec formally exists in the EDC system. The slice is complete when Mock RAVE is running, the POST succeeds, and the DB is updated.

## Acceptance Criteria

- [ ] `rave_push` node only runs when all fields in `state.pending_review` are resolved (either approved or escalated)
- [ ] Collects `state.approved_fields` and POSTs to `{RAVE_MOCK_URL}/api/rave/import`
- [ ] Stores returned `new_db_ECRF_id` (UUID string) in `state.rave_ecrf_id`
- [ ] Inserts/updates rows in `ecrf_specifications` table for each approved field with: `study_id`, `document_id`, `field_name`, `cdash_variable`, `data_type`, `domain`, `required`, `permissible_values`, `edit_check`, `confidence_score=final_confidence`, `validation_status="approved"`, `rave_ecrf_id`
- [ ] If Mock RAVE returns non-200, sets `state.error` with response body and does not write to DB
- [ ] `pytest tests/test_rave_push.py` — integration test with Mock RAVE service running via `httpx`, asserts 200 from RAVE, asserts `state.rave_ecrf_id` is valid UUID, asserts `ecrf_specifications` rows exist with correct `rave_ecrf_id`

## Test

```
tests/test_rave_push.py
  - test_post_to_rave_returns_200
  - test_rave_ecrf_id_stored_in_state
  - test_ecrf_specifications_rows_created
  - test_ecrf_specifications_have_correct_rave_id
  - test_non_200_from_rave_sets_error_state
```

## Out of Scope

- `feedback_embed` (issue-014)
- RAVE batch-export endpoint validation (covered in issue-005)
