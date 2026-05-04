# issue-009 — `llm_extraction` Node

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-008

## Description

Implement the `llm_extraction` node: build the full prompt from CDASH context, exemplar context, and optional correction context, call Groq `llama-3.3-70b-versatile`, parse the structured JSON response into `state.extracted_fields`. This node must handle three distinct call modes: (1) first-time extraction with CDASH context only, (2) extraction with exemplar context injected, (3) rework extraction with correction context injected. The slice is complete when all three modes produce valid parsed output.

## Acceptance Criteria

- [ ] Prompt construction assembles in order: system role block → CDASH context block → exemplar context block (omitted if empty) → correction context block (omitted if None) → protocol text → JSON output instruction
- [ ] JSON output instruction demands: `List[{ "field_name": str, "cdash_variable": str, "domain": str, "data_type": str, "permissible_values": List[str], "edit_check": str, "confidence_score": float, "reasoning": str }]`
- [ ] Response parsing handles: clean JSON, JSON wrapped in markdown fences (strip before parse), partial JSON (log warning, return partial)
- [ ] `state.extracted_fields` populated with parsed list
- [ ] If `state.correction_context` is non-None, it is injected into the prompt before the protocol text
- [ ] `pytest tests/test_llm_extraction.py` — mock Groq client, assert prompt contains all expected sections, assert response correctly parsed, assert correction_context injected when non-None

## Test

```
tests/test_llm_extraction.py
  - test_prompt_contains_cdash_context
  - test_prompt_contains_exemplar_context_when_present
  - test_prompt_contains_correction_context_when_present
  - test_clean_json_parsed_correctly
  - test_markdown_fenced_json_stripped_and_parsed
  - test_extracted_fields_have_all_required_keys
  - test_confidence_score_is_float_between_0_and_1
```

## Out of Scope

- Validation of extracted field values (issue-010)
- Correction context construction (issue-012)
