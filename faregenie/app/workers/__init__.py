"""Celery worker configuration."""

from celery import Celery

from faregenie.app.config import settings

celery_app = Celery(
    "faregenie",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "faregenie.app.workers.analysis_tasks",
        "faregenie.app.workers.monitoring_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_soft_time_limit=300,  # 5 minutes
    task_time_limit=600,  # 10 minutes
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    beat_schedule={
        "process-monitor-batch": {
            "task": "faregenie.app.workers.monitoring_tasks.process_monitor_batch",
            "schedule": 900.0,  # Every 15 minutes
        },
        "cleanup-expired": {
            "task": "faregenie.app.workers.monitoring_tasks.cleanup_expired",
            "schedule": 86400.0,  # Daily
        },
    },
)
