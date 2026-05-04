# issue-008 — `pdf_ingest` & `rag_retrieval` Nodes

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-007

## Description

Implement the first two nodes of the eCRF agent pipeline. `pdf_ingest` extracts text from a protocol PDF, chunks it, and embeds it into ChromaDB. `rag_retrieval` queries both `cdisc_cdash` and `exemplars` to populate the context fields in `AgentState`. Together these nodes constitute the knowledge-loading phase — all subsequent nodes depend on what they produce. The slice is complete when uploading a real PDF results in a populated `AgentState` with CDASH context ready for the LLM.

## Acceptance Criteria

### `pdf_ingest`
- [ ] Uses PyMuPDF (`fitz`) to extract full text from PDF filepath stored in `state.document_id`
- [ ] Stores full text in `state.protocol_text`
- [ ] Chunks text using 800-token windows with 100-token overlap
- [ ] Embeds each chunk into ChromaDB `protocol_chunks` collection with metadata: `{ study_id, document_id, page_number, chunk_index }`
- [ ] Stores chunk list in `state.protocol_chunks`

### `rag_retrieval`
- [ ] Queries `cdisc_cdash` with `state.protocol_text[:2000]` as query text, retrieves top-10 documents
- [ ] Queries `exemplars` with `state.session_id` as filter + domain keywords from protocol text, retrieves top-5 documents (returns empty list if collection is empty — no error)
- [ ] Populates `state.cdash_context` and `state.exemplar_context`

### Tests
- [ ] `pytest tests/test_pdf_ingest.py` — upload fixture PDF (10-page oncology protocol), assert `state.protocol_text` non-empty, assert `protocol_chunks` collection contains ≥ 5 docs tagged with correct `study_id`
- [ ] `pytest tests/test_rag_retrieval.py` — with seeded CDASH collection, assert `state.cdash_context` has 10 items, assert "demographics" query returns item with `domain="DM"` in top-3, assert `state.exemplar_context` is empty list for fresh `session_id`

## Test

```
tests/test_pdf_ingest.py
  - test_protocol_text_extracted
  - test_chunks_embedded_to_chromadb
  - test_chunk_metadata_correct

tests/test_rag_retrieval.py
  - test_cdash_context_length_10
  - test_dm_domain_in_demographics_query
  - test_exemplar_context_empty_for_fresh_session
```

## Out of Scope

- Exemplar retrieval logic for non-empty sessions (issue-015 tests this end-to-end)
