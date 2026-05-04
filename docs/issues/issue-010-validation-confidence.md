# issue-010 — `validation` Node & Hybrid Confidence Scoring

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-009, issue-003

## Description

Implement the `validation` node: run 4 CDASH cross-checks per extracted field, compute the hybrid confidence score, and route fields into `approved_fields` (≥ 0.85) or `pending_review` (< 0.85). This is the quality gate of the entire eCRF pipeline — it determines which fields auto-approve and which go to human review. The slice is complete when the scoring formula is verified against known inputs and routing is confirmed by tests.

## Acceptance Criteria

- [ ] 4 checks per field implemented in `agents/ecrf/nodes.py::validation`:
  1. `cdash_variable` exists in `cdisc_cdash` ChromaDB collection (vector query, exact metadata match)
  2. `data_type` matches the `data_type` metadata in the retrieved CDASH doc
  3. `permissible_values` is non-empty if CDASH doc has a codelist
  4. `edit_check` is parseable as a Python expression (use `ast.parse`, catch `SyntaxError`)
- [ ] `validation_score = checks_passed / 4` (float 0.0–1.0)
- [ ] `final_confidence = 0.6 * llm_confidence + 0.4 * validation_score`
- [ ] `final_confidence` appended to each field dict as `"final_confidence": float`
- [ ] Fields with `final_confidence >= 0.85` moved to `state.approved_fields`
- [ ] Fields with `final_confidence < 0.85` moved to `state.pending_review`
- [ ] `state.validated_fields` contains all fields (both approved and pending) with `final_confidence` set
- [ ] `pytest tests/test_validation.py` passes all cases below

## Test

```
tests/test_validation.py
  - test_perfect_field_gets_high_final_confidence
  - test_wrong_data_type_reduces_score
  - test_missing_cdash_variable_reduces_score
  - test_unparseable_edit_check_reduces_score
  - test_threshold_085_routes_to_approved
  - test_below_threshold_routes_to_pending_review
  - test_formula_weights_correct (assert 0.6/0.4 split)
```

## Out of Scope

- Human review interrupt (issue-011)
- ChromaDB write operations (issue-003 and issue-015)
