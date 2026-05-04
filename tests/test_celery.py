import os
import pytest
from dotenv import load_dotenv
from workers.celery_app import celery_app
import workers.tasks  # Import to register tasks with Celery app

# Load environment variables
load_dotenv()

def test_celery_app_broker_configuration():
    """Verify Celery app uses Redis as broker"""
    expected_broker = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    assert celery_app.conf.broker_url == expected_broker

def test_celery_app_result_backend_configuration():
    """Verify Celery app uses Redis as result backend"""
    expected_backend = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    assert celery_app.conf.result_backend == expected_backend

def test_celery_app_serialization_configuration():
    """Verify Celery app uses JSON serialization"""
    assert celery_app.conf.task_serializer == "json"
    assert celery_app.conf.result_serializer == "json"
    assert "json" in celery_app.conf.accept_content

def test_celery_app_includes_task_modules():
    """Verify Celery app includes workers.tasks module"""
    assert "workers.tasks" in celery_app.conf.include

def test_health_check_task_registered():
    """Verify health_check task is registered in Celery app"""
    assert "workers.tasks.health_check" in celery_app.tasks

def test_add_task_registered():
    """Verify add task is registered in Celery app"""
    assert "workers.tasks.add" in celery_app.tasks
