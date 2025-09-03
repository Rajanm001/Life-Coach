"""Notification service for sending notifications via different platforms."""
import logging
from typing import Dict, Any
from datetime import datetime

from ..database.database import get_db
from ..models.models import Notification

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending notifications across different platforms."""

    @staticmethod
    async def send_notification(
        notification: Notification, platform: str | None = None
    ) -> bool:
        """Send a notification via the specified platform."""
        try:
            platform = platform or notification.platform

            if platform == "telegram" or notification.platform == "telegram":
                return await NotificationService._send_telegram_notification(
                    notification
                )
            elif platform == "whatsapp" or notification.platform == "whatsapp":
                return await NotificationService._send_whatsapp_notification(
                    notification
                )
            elif platform == "email" or notification.platform == "email":
                return await NotificationService._send_email_notification(
                    notification
                )
            else:
                logger.error(f"Unsupported platform: {platform}")
                return False

        except Exception as e:
            logger.error(f"Error sending notification {notification.id}: {e}")
            return False

    @staticmethod
    async def _send_telegram_notification(notification: Notification) -> bool:
        """Send notification via Telegram."""
        try:
            # Import here to avoid circular imports
            from .services.telegram_service import TelegramService

            # Get user ID from notification
            async for session in get_db():
                # Get user to find telegram_id
                user = await session.get(
                    notification.__class__.__name__.replace(
                        'Notification', 'User'
                    ),
                    notification.user_id
                )
                if not user or not user.telegram_id:
                    logger.error(
                        f"No telegram ID found for user {notification.user_id}"
                    )
                    return False

                # Send message via Telegram
                success = await TelegramService.send_message(
                    chat_id=user.telegram_id,
                    text=f"{notification.title}\n\n{notification.message}"
                )

                if success:
                    logger.info(
                        f"Telegram notification sent to user {notification.user_id}"
                    )
                else:
                    logger.error(
                        f"Failed to send Telegram notification to user "
                        f"{notification.user_id}"
                    )

                return success

        except Exception as e:
            logger.error(f"Error sending Telegram notification: {e}")
            return False

    @staticmethod
    async def _send_whatsapp_notification(notification: Notification) -> bool:
        """Send notification via WhatsApp."""
        try:
            # Import here to avoid circular imports
            from .services.whatsapp_service import WhatsAppService

            # Get user phone number
            async for session in get_db():
                # Get user to find phone number
                user = await session.get(
                    notification.__class__.__name__.replace('Notification', 'User'),
                    notification.user_id
                )
                if not user or not user.phone_number:
                    logger.error(f"No phone number found for user {notification.user_id}")
                    return False

                # Send message via WhatsApp
                success = await WhatsAppService.send_message(
                    phone_number=user.phone_number,
                    message=f"{notification.title}\n\n{notification.message}"
                )

                if success:
                    logger.info(f"WhatsApp notification sent to user {notification.user_id}")
                else:
                    logger.error(f"Failed to send WhatsApp notification to user {notification.user_id}")

                return success

        except Exception as e:
            logger.error(f"Error sending WhatsApp notification: {e}")
            return False

    @staticmethod
    async def _send_email_notification(notification: Notification) -> bool:
        """Send notification via email."""
        try:
            # Import here to avoid circular imports
            from .services.email_service import EmailService

            # Get user email
            async for session in get_db():
                # Get user to find email
                user = await session.get(
                    notification.__class__.__name__.replace('Notification', 'User'),
                    notification.user_id
                )
                if not user or not user.email:
                    logger.error(f"No email found for user {notification.user_id}")
                    return False

                # Send email
                success = await EmailService.send_email(
                    to_email=user.email,
                    subject=notification.title,
                    body=notification.message
                )

                if success:
                    logger.info(f"Email notification sent to user {notification.user_id}")
                else:
                    logger.error(f"Failed to send email notification to user {notification.user_id}")

                return success

        except Exception as e:
            logger.error(f"Error sending email notification: {e}")
            return False

    @staticmethod
    async def send_bulk_notifications(
        notifications: list, platform: str | None = None
    ) -> Dict[str, int]:
        """Send multiple notifications in bulk."""
        sent_count = 0
        failed_count = 0

        for notification in notifications:
            try:
                platform_to_use = platform or notification.platform
                success = await NotificationService.send_notification(
                    notification, platform_to_use
                )

                if success:
                    sent_count += 1
                else:
                    failed_count += 1

            except Exception as e:
                logger.error(
                    f"Error in bulk send for notification {notification.id}: {e}"
                )
                failed_count += 1

        return {"sent": sent_count, "failed": failed_count}

    @staticmethod
    async def schedule_notification(
        user_id: str,
        title: str,
        message: str,
        scheduled_time: datetime,
        platform: str = "telegram",
        notification_type: str = "general",
        metadata: Dict[str, Any] | None = None
    ) -> bool:
        """Schedule a notification for future sending."""
        try:
            async for session in get_db():
                notification = Notification(
                    user_id=user_id,
                    title=title,
                    message=message,
                    type=notification_type,
                    status="pending",
                    scheduled_time=scheduled_time,
                    platform=platform,
                    notification_metadata=metadata or {}
                )

                session.add(notification)
                await session.commit()
                await session.refresh(notification)

                logger.info(
                    f"Notification scheduled for user {user_id} at {scheduled_time}"
                )
                return True

        except Exception as e:
            logger.error(f"Error scheduling notification: {e}")
            return False
