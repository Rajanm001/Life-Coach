"""Celery tasks for background processing in Zoe AI Life Coach."""
import logging
from datetime import datetime, timedelta, timezone
from typing import List

from .celery_app import celery_app
from .database.database import get_db
from .models.models import Notification, Reminder, User
from .agents.reminder_agent import ReminderAgent
from .services.notification_service import NotificationService

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="send_pending_notifications")
def send_pending_notifications(self):
    """Send all pending notifications that are due."""
    logger.info("Starting send_pending_notifications task")

    async def _send_notifications():
        sent_count = 0
        failed_count = 0

        async for session in get_db():
            # Get pending notifications that are due
            now = datetime.now(timezone.utc)
            result = await session.execute(
                session.query(Notification).filter(
                    Notification.status == "pending",
                    Notification.scheduled_time <= now
                ).limit(50)  # Process in batches
            )
            notifications = result.scalars().all()

            for notification in notifications:
                try:
                    # Send notification based on platform
                    success = await NotificationService.send_notification(
                        notification
                    )

                    if success:
                        notification.status = "sent"
                        notification.sent_time = now
                        sent_count += 1
                        logger.info(f"Sent notification {notification.id}")
                    else:
                        notification.status = "failed"
                        failed_count += 1
                        logger.error(
                            f"Failed to send notification {notification.id}"
                        )

                except Exception as e:
                    logger.error(
                        f"Error sending notification {notification.id}: {e}"
                    )
                    notification.status = "failed"
                    failed_count += 1

            await session.commit()

        return {"sent": sent_count, "failed": failed_count}

    # Run the async function
    import asyncio
    result = asyncio.run(_send_notifications())
    logger.info(f"send_pending_notifications completed: {result}")
    return result


@celery_app.task(bind=True, name="process_reminders")
def process_reminders(self):
    """Process and send reminders that are due."""
    logger.info("Starting process_reminders task")

    async def _process_reminders():
        processed_count = 0

        async for session in get_db():
            # Get active reminders that are due
            now = datetime.now(timezone.utc)
            result = await session.execute(
                session.query(Reminder).filter(
                    Reminder.status == "active",
                    Reminder.scheduled_time <= now
                ).limit(50)  # Process in batches
            )
            reminders = result.scalars().all()

            for reminder in reminders:
                try:
                    # Create notification for the reminder
                    notification = Notification(
                        user_id=reminder.user_id,
                        title=f"Reminder: {reminder.reminder_type}",
                        message=reminder.message,
                        type="reminder",
                        status="pending",
                        scheduled_time=now,
                        platform="telegram",  # Default to telegram
                        notification_metadata={
                            "reminder_id": str(reminder.id),
                            "goal_id": str(reminder.goal_id) if reminder.goal_id else None
                        }
                    )

                    session.add(notification)
                    processed_count += 1

                    # Mark reminder as processed
                    reminder.status = "processed"

                    logger.info(f"Processed reminder {reminder.id}")

                except Exception as e:
                    logger.error(f"Error processing reminder {reminder.id}: {e}")

            await session.commit()

        return {"processed": processed_count}

    # Run the async function
    import asyncio
    result = asyncio.run(_process_reminders())
    logger.info(f"process_reminders completed: {result}")
    return result


@celery_app.task(bind=True, name="send_notification")
def send_notification(self, notification_id: str, platform: str = "telegram"):
    """Send a specific notification."""
    logger.info(f"Starting send_notification task for {notification_id}")

    async def _send_notification():
        async for session in get_db():
            try:
                from ..models.models import Notification
                notification = await session.get(Notification, notification_id)
                if not notification:
                    logger.error(f"Notification {notification_id} not found")
                    return {"success": False, "error": "Notification not found"}

                # Send notification
                success = await NotificationService.send_notification(
                    notification, platform
                )

                if success:
                    notification.status = "sent"
                    notification.sent_time = datetime.now(timezone.utc)
                    logger.info(f"Sent notification {notification_id}")
                else:
                    notification.status = "failed"
                    logger.error(f"Failed to send notification {notification_id}")

                await session.commit()
                return {"success": success}

            except Exception as e:
                logger.error(f"Error sending notification {notification_id}: {e}")
                return {"success": False, "error": str(e)}

    # Run the async function
    import asyncio
    result = asyncio.run(_send_notification())
    return result


@celery_app.task(bind=True, name="generate_smart_reminders")
def generate_smart_reminders(self, user_id: str):
    """Generate smart reminders for a user based on their goals and progress."""
    logger.info(f"Starting generate_smart_reminders task for user {user_id}")

    async def _generate_reminders():
        async for session in get_db():
            try:
                # Get user
                user = await session.get(User, user_id)
                if not user:
                    logger.error(f"User {user_id} not found")
                    return {"success": False, "error": "User not found"}

                # Use ReminderAgent to generate smart reminders
                reminder_agent = ReminderAgent()
                reminders_data = await reminder_agent.generate_smart_reminders(user_id)

                created_count = 0
                for reminder_data in reminders_data:
                    try:
                        reminder = Reminder(
                            user_id=user_id,
                            goal_id=reminder_data.get("goal_id"),
                            reminder_type=reminder_data.get("type", "general"),
                            message=reminder_data.get("message", ""),
                            scheduled_time=reminder_data.get("scheduled_time"),
                            status="active"
                        )

                        session.add(reminder)
                        created_count += 1

                    except Exception as e:
                        logger.error(f"Error creating reminder: {e}")

                await session.commit()
                logger.info(f"Generated {created_count} smart reminders for user {user_id}")
                return {"success": True, "created": created_count}

            except Exception as e:
                logger.error(f"Error generating smart reminders for user {user_id}: {e}")
                return {"success": False, "error": str(e)}

    # Run the async function
    import asyncio
    result = asyncio.run(_generate_reminders())
    return result


@celery_app.task(bind=True, name="cleanup_old_data")
def cleanup_old_data(self):
    """Clean up old notifications and completed reminders."""
    logger.info("Starting cleanup_old_data task")

    async def _cleanup():
        async for session in get_db():
            try:
                # Delete old sent notifications (older than 30 days)
                cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
                result = await session.execute(
                    session.query(Notification).filter(
                        Notification.status.in_(["sent", "failed"]),
                        Notification.created_at < cutoff_date
                    )
                )
                old_notifications = result.scalars().all()

                deleted_notifications = 0
                for notification in old_notifications:
                    await session.delete(notification)
                    deleted_notifications += 1

                # Delete old processed reminders (older than 90 days)
                cutoff_date = datetime.now(timezone.utc) - timedelta(days=90)
                result = await session.execute(
                    session.query(Reminder).filter(
                        Reminder.status == "processed",
                        Reminder.created_at < cutoff_date
                    )
                )
                old_reminders = result.scalars().all()

                deleted_reminders = 0
                for reminder in old_reminders:
                    await session.delete(reminder)
                    deleted_reminders += 1

                await session.commit()

                logger.info(f"Cleaned up {deleted_notifications} notifications and {deleted_reminders} reminders")
                return {
                    "success": True,
                    "deleted_notifications": deleted_notifications,
                    "deleted_reminders": deleted_reminders
                }

            except Exception as e:
                logger.error(f"Error during cleanup: {e}")
                return {"success": False, "error": str(e)}

    # Run the async function
    import asyncio
    result = asyncio.run(_cleanup())
    return result


@celery_app.task(bind=True, name="send_bulk_notifications")
def send_bulk_notifications(self, notification_ids: List[str], platform: str = "telegram"):
    """Send multiple notifications in bulk."""
    logger.info(f"Starting send_bulk_notifications task for {len(notification_ids)} notifications")

    async def _send_bulk():
        sent_count = 0
        failed_count = 0

        async for session in get_db():
            for notification_id in notification_ids:
                try:
                    notification = await session.get(Notification, notification_id)
                    if not notification:
                        logger.error(f"Notification {notification_id} not found")
                        failed_count += 1
                        continue

                    # Send notification
                    success = await NotificationService.send_notification(
                        notification, platform
                    )

                    if success:
                        notification.status = "sent"
                        notification.sent_time = datetime.now(timezone.utc)
                        sent_count += 1
                        logger.info(f"Sent notification {notification_id}")
                    else:
                        notification.status = "failed"
                        failed_count += 1
                        logger.error(f"Failed to send notification {notification_id}")

                except Exception as e:
                    logger.error(f"Error sending notification {notification_id}: {e}")
                    failed_count += 1

            await session.commit()

        return {"sent": sent_count, "failed": failed_count}

    # Run the async function
    import asyncio
    result = asyncio.run(_send_bulk())
    logger.info(f"send_bulk_notifications completed: {result}")
    return result