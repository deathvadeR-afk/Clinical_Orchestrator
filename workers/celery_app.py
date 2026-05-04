"""
Celery Application Configuration for DM Clinical Orchestrator

Windows Compatibility Note:
- Default prefork pool causes PermissionError [WinError 5] on Windows
- Use --pool=solo for Windows development: celery -A workers.celery_app worker --loglevel=info --pool=solo
- Alternatively, use scripts/start_celery_worker.ps1 (recommended for Windows)
- For production (Linux), prefork pool works correctly without issues
"""

import os
from celery import Celery
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get Redis URL from environment, fallback to default
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Initialize Celery application
celery_app = Celery(
    "workers",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["workers.tasks"]
)

# Configure Celery to use JSON serialization
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    # Windows-compatible settings
    worker_pool_restarts=True,  # Allow worker pool restarts on failure
    task_track_started=True,
)

if __name__ == "__main__":
    # Windows-compatible worker startup
    # Run with: celery -A workers.celery_app worker --loglevel=info --pool=solo
    celery_app.start()
