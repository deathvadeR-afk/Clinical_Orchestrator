# issue-004 — Redis & Celery Worker Setup

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-001

## Description

Install and configure Redis bare-metal and wire up a Celery Worker application. This slice verifies that Celery can enqueue and execute a task end-to-end. No agent logic — just infrastructure. The slice is complete when `celery ping` returns `pong` and a trivial test task executes successfully.

## Acceptance Criteria

- [ ] Redis running locally on default port `6379`
- [ ] `workers/app.py` defines Celery app pointed at `REDIS_URL` from `.env`
- [ ] `workers/tasks.py` contains a single `health_task` that returns `"ok"`
- [ ] `pytest tests/test_celery.py` passes — asserts `celery ping` returns `{'pong': True}` and `health_task.delay().get(timeout=5)` returns `"ok"`
- [ ] `celery -A workers.app worker --loglevel=info` starts without errors (manual verification)

## Test

```
tests/test_celery.py
  - test_celery_ping
  - test_health_task_executes
```

## Out of Scope

- Celery Beat (Phase 3 — Risk Agent only)
- Any agent task registration (per-agent issues)
