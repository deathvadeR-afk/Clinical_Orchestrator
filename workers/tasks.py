from workers.celery_app import celery_app

@celery_app.task
def health_check():
    """Sample task to verify Celery worker is operational"""
    return "ok"

@celery_app.task
def add(x: int, y: int):
    """Sample addition task for testing Celery task execution"""
    return x + y
