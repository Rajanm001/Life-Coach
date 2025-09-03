"""API routes for reminder management."""
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.database import get_db
from ...agents.reminder_agent import ReminderAgent, Reminder
from ...models.models import User
from ...auth.auth import get_current_user

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("/create")
async def create_reminder(
    title: str,
    message: str,
    reminder_type: str = "custom",
    frequency: str = "once",
    scheduled_time: Optional[str] = None,
    goal_id: Optional[str] = None,
    platform: str = "telegram",
    platform_id: Optional[str] = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Create a new reminder."""
    try:
        from datetime import datetime, timezone
        from ...agents.reminder_agent import ReminderType, ReminderFrequency

        # Parse reminder type and frequency
        try:
            rem_type = ReminderType(reminder_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid reminder type: {reminder_type}"
            )

        try:
            freq = ReminderFrequency(frequency)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid frequency: {frequency}"
            )

        # Parse scheduled time
        scheduled_dt = None
        if scheduled_time:
            try:
                scheduled_dt = datetime.fromisoformat(scheduled_time)
                if scheduled_dt.tzinfo is None:
                    scheduled_dt = scheduled_dt.replace(tzinfo=timezone.utc)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid scheduled_time format. Use ISO format."
                )

        reminder = Reminder(
            user_id=str(user.id),
            title=title,
            message=message,
            reminder_type=rem_type,
            frequency=freq,
            scheduled_time=scheduled_dt,
            goal_id=goal_id,
            platform=platform,
            platform_id=platform_id
        )

        async with ReminderAgent() as agent:
            reminder_id = await agent.create_reminder(reminder)

        return {
            "reminder_id": reminder_id,
            "message": "Reminder created successfully"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create reminder: {str(e)}"
        )


@router.get("/list")
async def get_user_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get all reminders for the current user."""
    try:
        async with ReminderAgent() as agent:
            reminders = await agent.get_user_reminders(str(user.id))

        return {
            "reminders": [
                {
                    "id": r.id,
                    "title": r.title,
                    "message": r.message,
                    "type": r.reminder_type.value,
                    "frequency": r.frequency.value,
                    "scheduled_time": r.scheduled_time.isoformat() if r.scheduled_time else None,
                    "is_active": r.is_active,
                    "goal_id": r.goal_id,
                    "platform": r.platform,
                    "platform_id": r.platform_id,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                    "last_sent": r.last_sent.isoformat() if r.last_sent else None,
                    "next_send": r.next_send.isoformat() if r.next_send else None,
                    "send_count": r.send_count
                }
                for r in reminders
            ]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve reminders: {str(e)}"
        )


@router.put("/{reminder_id}")
async def update_reminder(
    reminder_id: str,
    title: Optional[str] = None,
    message: Optional[str] = None,
    is_active: Optional[bool] = None,
    platform: Optional[str] = None,
    platform_id: Optional[str] = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Update an existing reminder."""
    try:
        updates = {}
        if title is not None:
            updates["title"] = title
        if message is not None:
            updates["message"] = message
        if is_active is not None:
            updates["is_active"] = is_active
        if platform is not None:
            updates["platform"] = platform
        if platform_id is not None:
            updates["platform_id"] = platform_id

        async with ReminderAgent() as agent:
            success = await agent.update_reminder(reminder_id, updates)

        if not success:
            raise HTTPException(
                status_code=404,
                detail="Reminder not found"
            )

        return {"message": "Reminder updated successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update reminder: {str(e)}"
        )


@router.delete("/{reminder_id}")
async def delete_reminder(
    reminder_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Delete a reminder."""
    try:
        async with ReminderAgent() as agent:
            success = await agent.delete_reminder(reminder_id)

        if not success:
            raise HTTPException(
                status_code=404,
                detail="Reminder not found"
            )

        return {"message": "Reminder deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete reminder: {str(e)}"
        )


@router.post("/generate/goal-reminders")
async def generate_goal_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Generate reminders based on user's goals."""
    try:
        async with ReminderAgent() as agent:
            reminders = await agent.generate_goal_reminders(str(user.id))

        return {
            "reminders": [
                {
                    "title": r.title,
                    "message": r.message,
                    "type": r.reminder_type.value,
                    "scheduled_time": r.scheduled_time.isoformat() if r.scheduled_time else None,
                    "goal_id": r.goal_id
                }
                for r in reminders
            ],
            "count": len(reminders)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate goal reminders: {str(e)}"
        )


@router.post("/generate/daily-checkins")
async def generate_daily_checkins(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Generate daily check-in reminders."""
    try:
        async with ReminderAgent() as agent:
            reminders = await agent.generate_daily_checkins(str(user.id))

        return {
            "reminders": [
                {
                    "title": r.title,
                    "message": r.message,
                    "type": r.reminder_type.value,
                    "scheduled_time": r.scheduled_time.isoformat() if r.scheduled_time else None
                }
                for r in reminders
            ],
            "count": len(reminders)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate daily check-ins: {str(e)}"
        )


@router.post("/generate/motivational")
async def generate_motivational_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Generate motivational reminders based on progress."""
    try:
        async with ReminderAgent() as agent:
            reminders = await agent.generate_motivational_reminders(str(user.id))

        return {
            "reminders": [
                {
                    "title": r.title,
                    "message": r.message,
                    "type": r.reminder_type.value,
                    "scheduled_time": r.scheduled_time.isoformat() if r.scheduled_time else None
                }
                for r in reminders
            ],
            "count": len(reminders)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate motivational reminders: {str(e)}"
        )


@router.post("/generate/smart")
async def generate_smart_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Automatically generate smart reminders based on user behavior."""
    try:
        async with ReminderAgent() as agent:
            reminder_ids = await agent.schedule_smart_reminders(str(user.id))

        return {
            "reminder_ids": reminder_ids,
            "count": len(reminder_ids),
            "message": f"Generated {len(reminder_ids)} smart reminders"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate smart reminders: {str(e)}"
        )


@router.get("/stats")
async def get_reminder_stats(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get reminder statistics for the user."""
    try:
        async with ReminderAgent() as agent:
            stats = await agent.get_reminder_stats(str(user.id))

        return stats

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get reminder stats: {str(e)}"
        )


@router.post("/send/{reminder_id}")
async def send_reminder_now(
    reminder_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Send a specific reminder immediately."""
    try:
        # In a real implementation, you'd look up the reminder first
        # For now, we'll create a dummy reminder for testing
        reminder = Reminder(
            id=reminder_id,
            user_id=str(user.id),
            title="Test Reminder",
            message="This is a test reminder",
            platform="telegram",
            platform_id="test_chat_id"
        )

        async with ReminderAgent() as agent:
            success = await agent.send_reminder(reminder)

        if success:
            return {"message": "Reminder sent successfully"}
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to send reminder"
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send reminder: {str(e)}"
        )


@router.post("/send-pending")
async def send_pending_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Send all pending reminders that are due."""
    try:
        async with ReminderAgent() as agent:
            stats = await agent.send_pending_reminders()

        return {
            "message": f"Sent {stats['sent']} reminders",
            "stats": stats
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send pending reminders: {str(e)}"
        )
