# issue-003 — ChromaDB Setup & CDASH Seeding

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-001

## Description

Initialise ChromaDB `PersistentClient`, create all 3 collections, and seed the `cdisc_cdash` collection from the NCI FTP CDASH controlled terminology Excel file. This slice is complete when a query for "adverse event" returns AE domain variables in the top-5 results — proving the RAG foundation is ready for the eCRF agent.

## Acceptance Criteria

- [ ] NCI FTP CDASH controlled terminology Excel downloaded to `data/cdash_terminology.xlsx` (gitignored but documented in `scripts/README.md`)
- [ ] `scripts/seed_chromadb.py` parses the Excel file, extracts columns: variable name, definition, domain, data type, permissible values, SDTM mapping; embeds each row as a ChromaDB document with those fields as metadata
- [ ] `cdisc_cdash` collection contains ≥ 500 documents after seeding
- [ ] `exemplars` and `protocol_chunks` collections created (empty, ready to receive runtime writes)
- [ ] `shared/chromadb_client.py` exports a single `get_chroma_client()` function using `chromadb.PersistentClient(path=CHROMADB_PATH)`
- [ ] `pytest tests/test_cdash_seeding.py` passes — asserts collection count ≥ 500, asserts query for "adverse event" returns document with `domain="AE"` in top-5

## Test

```
tests/test_cdash_seeding.py
  - test_collection_count_above_threshold
  - test_ae_query_returns_ae_domain
  - test_exemplars_collection_exists_and_empty
  - test_protocol_chunks_collection_exists_and_empty
```

## Setup Note

Download URL: `https://evs.nci.nih.gov/ftp1/CDISC/CDASH/` — select the latest `.xlsx` file from the CDASH directory.

## Out of Scope

- Exemplars seeding (written at runtime by `feedback_embed` node)
- Protocol chunks seeding (written at runtime by `pdf_ingest` node)
