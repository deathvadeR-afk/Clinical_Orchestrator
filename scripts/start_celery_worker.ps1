# Celery Worker Startup Script for Windows
# This script starts Celery with the 'solo' pool to avoid Windows prefork issues
# The solo pool runs tasks in the main thread, eliminating PermissionError [WinError 5]

Write-Host "Starting Celery Worker for DM Clinical Orchestrator..." -ForegroundColor Green
Write-Host "Using 'solo' pool for Windows compatibility..." -ForegroundColor Yellow

# Check if virtual environment exists and activate it
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment (venv)..." -ForegroundColor Cyan
    . .\venv\Scripts\Activate.ps1
} elseif (Test-Path ".venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment (.venv)..." -ForegroundColor Cyan
    . .\.venv\Scripts\Activate.ps1
}

# Start Celery worker with solo pool (Windows-compatible)
Write-Host "`nStarting Celery worker with solo pool..." -ForegroundColor Green
celery -A workers.celery_app worker --loglevel=info --pool=solo

# Alternative pools (uncomment if needed):
# --pool=threads  (uses threading, still concurrent but subject to GIL)
# --pool=prefork  (default, but causes PermissionError on Windows)
