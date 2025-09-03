"""Notification MCP Server for managing notifications and reminders."""
from typing import Any, Dict, Optional
import uuid
from datetime import datetime

from mcp.server import Server
import mcp.server

from ..database.database import get_db
from ..models.models import User, Notification

# Constants
INVALID_USER_ID_ERROR = "Invalid user ID format"
INVALID_NOTIFICATION_ID_ERROR = "Invalid notification ID format"
USER_NOT_FOUND_ERROR = "User not found"
NOTIFICATION_NOT_FOUND_ERROR = "Notification not found"


class NotificationServer:
    """MCP Server for managing notifications and reminders."""

    def __init__(self):
        self.server = Server("notification")

    def _validate_user_id(self, user_id: str) -> Optional[uuid.UUID]:
        """Validate and convert user ID to UUID."""
        try:
            return uuid.UUID(user_id)
        except ValueError:
            return None

    def _validate_notification_id(
        self, notification_id: str
    ) -> Optional[uuid.UUID]:
        """Validate and convert notification ID to UUID."""
        try:
            return uuid.UUID(notification_id)
        except ValueError:
            return None

    def _parse_datetime(self, datetime_str: str) -> Optional[datetime]:
        """Parse datetime string."""
        try:
            return datetime.fromisoformat(datetime_str)
        except ValueError:
            return None

    @mcp.server.tool()
    async def get_user_notifications(
        self,
        user_id: str,
        status: Optional[str] = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """Get user's notifications, optionally filtered by status."""
        user_uuid = self._validate_user_id(user_id)
        if not user_uuid:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            query = session.query(Notification).filter(
                Notification.user_id == user_uuid
            )

            if status:
                query = query.filter(Notification.status == status)

            result = await session.execute(
                query.order_by(Notification.scheduled_time.desc()).limit(limit)
            )
            notifications = result.scalars().all()

            return {
                "notifications": [
                    {
                        "id": str(notification.id),
                        "title": notification.title,
                        "message": notification.message,
                        "type": notification.type,
                        "status": notification.status,
                        "scheduled_time": (
                            notification.scheduled_time.isoformat()
                        ),
                        "sent_time": (
                            notification.sent_time.isoformat()
                            if notification.sent_time else None
                        ),
                        "platform": notification.platform,
                        "metadata": notification.notification_metadata,
                        "created_at": notification.created_at.isoformat()
                    }
                    for notification in notifications
                ]
            }

    @mcp.server.tool()
    async def create_notification(
        self,
        user_id: str,
        title: str,
        message: str,
        notification_type: str,
        scheduled_time: str,
        platform: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a new notification."""
        user_uuid = self._validate_user_id(user_id)
        if not user_uuid:
            return {"error": INVALID_USER_ID_ERROR}

        scheduled_datetime = self._parse_datetime(scheduled_time)
        if not scheduled_datetime:
            return {"error": "Invalid scheduled_time format"}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            notification = Notification(
                user_id=user_uuid,
                title=title,
                message=message,
                type=notification_type,
                status="pending",
                scheduled_time=scheduled_datetime,
                platform=platform,
                notification_metadata=metadata or {}
            )

            session.add(notification)
            await session.commit()
            await session.refresh(notification)

            return {
                "success": True,
                "notification_id": str(notification.id),
                "message": "Notification created successfully"
            }

    @mcp.server.tool()
    async def update_notification_status(
        self,
        notification_id: str,
        status: str,
        sent_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update notification status."""
        notification_uuid = self._validate_notification_id(notification_id)
        if not notification_uuid:
            return {"error": INVALID_NOTIFICATION_ID_ERROR}

        async for session in get_db():
            notification = await session.get(Notification, notification_uuid)
            if not notification:
                return {"error": NOTIFICATION_NOT_FOUND_ERROR}

            notification.status = status
            if sent_time:
                sent_datetime = self._parse_datetime(sent_time)
                if sent_datetime:
                    notification.sent_time = sent_datetime

            await session.commit()
            return {"success": True, "message": "Notification status updated"}

    @mcp.server.tool()
    async def delete_notification(
        self,
        notification_id: str
    ) -> Dict[str, Any]:
        """Delete a notification."""
        notification_uuid = self._validate_notification_id(notification_id)
        if not notification_uuid:
            return {"error": INVALID_NOTIFICATION_ID_ERROR}

        async for session in get_db():
            notification = await session.get(Notification, notification_uuid)
            if not notification:
                return {"error": NOTIFICATION_NOT_FOUND_ERROR}

            await session.delete(notification)
            await session.commit()

            return {"success": True, "message": "Notification deleted"}

    @mcp.server.tool()
    async def get_pending_notifications(
        self,
        before_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get all pending notifications, optionally before a specific time."""
        async for session in get_db():
            query = session.query(Notification).filter(
                Notification.status == "pending"
            )

            if before_time:
                before_datetime = self._parse_datetime(before_time)
                if before_datetime:
                    query = query.filter(
                        Notification.scheduled_time <= before_datetime
                    )

            result = await session.execute(
                query.order_by(Notification.scheduled_time.asc())
            )
            notifications = result.scalars().all()

            return {
                "pending_notifications": [
                    {
                        "id": str(notification.id),
                        "user_id": str(notification.user_id),
                        "title": notification.title,
                        "message": notification.message,
                        "type": notification.type,
                        "scheduled_time": (
                            notification.scheduled_time.isoformat()
                        ),
                        "platform": notification.platform,
                        "metadata": notification.notification_metadata
                    }
                    for notification in notifications
                ]
            }

    @mcp.server.tool()
    async def get_notification_stats(
        self,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get notification statistics."""
        async for session in get_db():
            base_query = session.query(Notification)

            if user_id:
                user_uuid = self._validate_user_id(user_id)
                if user_uuid:
                    base_query = base_query.filter(
                        Notification.user_id == user_uuid
                    )

            # Count by status
            pending_count = await session.execute(
                base_query.filter(Notification.status == "pending")
            )
            sent_count = await session.execute(
                base_query.filter(Notification.status == "sent")
            )
            failed_count = await session.execute(
                base_query.filter(Notification.status == "failed")
            )

            return {
                "stats": {
                    "pending": len(pending_count.scalars().all()),
                    "sent": len(sent_count.scalars().all()),
                    "failed": len(failed_count.scalars().all())
                }
            }

    @mcp.server.tool()
    async def bulk_update_notifications(
        self,
        notification_ids: list,
        status: str,
        sent_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """Bulk update multiple notifications."""
        sent_datetime = None
        if sent_time:
            sent_datetime = self._parse_datetime(sent_time)
            if not sent_datetime:
                return {"error": "Invalid sent_time format"}

        updated_count = 0
        async for session in get_db():
            for notification_id in notification_ids:
                notification_uuid = self._validate_notification_id(
                    notification_id
                )
                if notification_uuid:
                    notification = await session.get(
                        Notification, notification_uuid
                    )
                    if notification:
                        notification.status = status
                        if sent_datetime:
                            notification.sent_time = sent_datetime
                        updated_count += 1

            await session.commit()

        return {
            "success": True,
            "updated_count": updated_count,
            "message": f"Updated {updated_count} notifications"
        }


# Global server instance
notification_server = NotificationServer()


async def run_notification_server():
    """Run the notification MCP server."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await notification_server.server.run(
            read_stream,
            write_stream,
            notification_server.server.create_initialization_options()
        )
