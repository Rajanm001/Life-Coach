"""Celery configuration and tasks for Zoe AI Life Coach."""
import os
from celery import Celery
from datetime import timedelta

# Use memory transport for development
celery_app = Celery(
    "zoe_life_coach",
    broker="memory://localhost/",
    backend="cache+memory://",
    include=["life_coach.tasks"]
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,

    # Worker settings
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_disable_rate_limits=False,

    # Result backend settings
    result_expires=3600,  # 1 hour

    # Beat scheduler settings (for periodic tasks)
    beat_schedule={
        "send-pending-notifications": {
            "task": "life_coach.tasks.send_pending_notifications",
            "schedule": timedelta(minutes=5),  # Every 5 minutes
        },
        "process-reminders": {
            "task": "life_coach.tasks.process_reminders",
            "schedule": timedelta(minutes=10),  # Every 10 minutes
        },
        "cleanup-old-data": {
            "task": "life_coach.tasks.cleanup_old_data",
            "schedule": timedelta(days=1),  # Daily
        },
    },
)
