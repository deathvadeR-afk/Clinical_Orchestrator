# issue-021 — End-to-End Verification & Done Gate

**Tag:** [HUMAN]  
**Status:** needs-triage  
**Blocked by:** issue-020

## Description

Run all four Done Definition gates from PRD Section 11. This is not a development issue — it is a structured verification session. Every gate must pass for the eCRF agent to be marked DONE. Gates 1–3 can be run AFK; Gate 4 (Feedback RAG Loop) requires manual observation of two consecutive protocol runs. The slice closes Phase 1 entirely.

## Acceptance Criteria

### Gate 1 — Happy Path End-to-End
- [ ] Upload APEX-301 protocol PDF with `study_id="APEX-301"`
- [ ] `POST /api/ecrf/run/{thread_id}` returns non-zero `approved_count`
- [ ] High-confidence fields auto-approved (no manual step)
- [ ] Low-confidence fields appear in review queue
- [ ] At least one field approved via Streamlit review panel
- [ ] `POST /api/ecrf/push/{thread_id}` returns valid `rave_ecrf_id`
- [ ] `ecrf_specifications` table populated with approved rows

### Gate 2 — Rework Loop
- [ ] Inject/select a low-confidence field
- [ ] Reject it with reason via Streamlit
- [ ] Verify `correction_context` contains original value + rejection reason (check via `GET /api/ecrf/status/{thread_id}`)
- [ ] Re-extraction produces different output for that field
- [ ] Second attempt approved
- [ ] Graph completes to RAVE push

### Gate 3 — TDD Coverage
- [ ] `pytest tests/ -v` returns 0 failures
- [ ] `pytest --cov=agents --cov=backend --cov-report=term-missing` shows ≥ 80% coverage for both directories
- [ ] All test files from issues 001–020 present and passing

### Gate 4 — Feedback RAG Loop *(manual, two-run sequence)*
- [ ] Run A: Upload Protocol A (any PDF). Make exactly one correction. Push to RAVE. Observe `exemplars` collection count increases by 1.
- [ ] Run B: Upload Protocol B (different PDF, same therapeutic domain). Before extraction, assert `exemplar_context` in `AgentState` is non-empty via `GET /api/ecrf/status/{thread_id}`.
- [ ] Compare Run B extracted output for the same `cdash_variable` that was corrected in Run A. Assert the value differs from Run A's pre-correction output.
- [ ] Document the difference in a comment in this issue.

## Completion Action

When all 4 gates pass:
- Update `issues/PRD-dm-agents-ecrf.md` status from `DRAFT` to `DONE`
- Git tag: `git tag ecrf-agent-v1.0`
- Begin Grill Me session for Query Management Agent (Phase 2)

## Out of Scope

- Query Management Agent (Phase 2 — separate Grill Me session)
- Risk Monitoring Agent (Phase 3 — separate Grill Me session)
