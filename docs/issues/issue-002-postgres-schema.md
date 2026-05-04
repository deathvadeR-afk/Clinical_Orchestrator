# issue-002 — PostgreSQL Schema & Alembic Migrations

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-001

## Description

Create all 12 database tables via Alembic migrations. This slice ends with a verified, queryable schema: SQLAlchemy models defined in `shared/db/models.py`, migration files generated, and a test that asserts all 12 tables exist with their expected columns. No data is inserted — schema only.

## Acceptance Criteria

- [ ] `shared/db/models.py` defines SQLAlchemy ORM models for all 12 tables: `studies`, `protocol_documents`, `ecrf_specifications`, `review_queue`, `feedback_log`, `data_queries`, `patients`, `sites`, `risk_scores`, `site_alerts`, `audit_log`, `users`
- [ ] `shared/db/session.py` exports `engine`, `SessionLocal`, `get_db` dependency
- [ ] `alembic.ini` and `alembic/env.py` configured against `DATABASE_URL` from `.env`
- [ ] `alembic upgrade head` runs without error on a clean `dm_agents` database
- [ ] `pytest tests/test_schema.py` passes — asserts all 12 tables present, spot-checks key column names on `ecrf_specifications` and `review_queue`

## Test

```
tests/test_schema.py
  - test_all_12_tables_exist
  - test_ecrf_specifications_columns
  - test_review_queue_columns
  - test_feedback_log_columns
```

## Out of Scope

- Seeding data (handled per-issue)
- Phase 2+ tables need not be validated beyond existence
