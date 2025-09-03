"""Reminder Agent for scheduling and notification management."""
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict

from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.database import get_db, async_session_factory
from ..models.models import Goal
from ..messaging.telegram_bot import TelegramBot


class ReminderType(Enum):
    """Types of reminders."""
    GOAL_DEADLINE = "goal_deadline"
    DAILY_CHECKIN = "daily_checkin"
    MOTIVATIONAL = "motivational"
    PROGRESS_UPDATE = "progress_update"
    STREAK_MAINTENANCE = "streak_maintenance"
    CUSTOM = "custom"


class ReminderFrequency(Enum):
    """Reminder frequency options."""
    ONCE = "once"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


@dataclass
class Reminder:
    """Reminder data structure."""
    id: Optional[str] = None
    user_id: str = ""
    title: str = ""
    message: str = ""
    reminder_type: ReminderType = ReminderType.CUSTOM
    frequency: ReminderFrequency = ReminderFrequency.ONCE
    scheduled_time: Optional[datetime] = None
    is_active: bool = True
    goal_id: Optional[str] = None
    platform: str = "telegram"  # telegram, whatsapp, email
    platform_id: Optional[str] = None  # chat_id, phone_number, email
    created_at: Optional[datetime] = None
    last_sent: Optional[datetime] = None
    next_send: Optional[datetime] = None
    send_count: int = 0
    max_sends: Optional[int] = None

    def __post_init__(self):
        if self.scheduled_time is None:
            self.scheduled_time = datetime.now(timezone.utc)
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)
        if self.next_send is None:
            self.next_send = self.scheduled_time


@dataclass
class ReminderTemplate:
    """Template for generating reminders."""
    type: ReminderType
    title_template: str
    message_template: str
    default_frequency: ReminderFrequency
    conditions: Dict[str, Any]


class ReminderAgent:
    """Agent for managing reminders and notifications."""

    def __init__(self):
        self.session: Optional[AsyncSession] = None
        self.telegram_bot: Optional[TelegramBot] = None

    async def __aenter__(self):
        self.session = async_session_factory()
        # Initialize messaging bots if available
        try:
            self.telegram_bot = TelegramBot()
        except Exception:
            self.telegram_bot = None

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
            self.session = None

    async def create_reminder(self, reminder: Reminder) -> str:
        """Create a new reminder."""
        if not self.session:
            async with self as agent:
                return await agent.create_reminder(reminder)

        # Validate reminder data
        if not reminder.user_id or not reminder.title or not reminder.message:
            raise ValueError("User ID, title, and message are required")

        # Set next send time based on frequency
        reminder.next_send = self._calculate_next_send_time(reminder)

        # Store reminder (in a real implementation, this would save to database)
        # For now, we'll use an in-memory approach
        reminder.id = f"reminder_{datetime.now().timestamp()}"
        reminder.created_at = datetime.now(timezone.utc)

        return reminder.id

    async def get_user_reminders(self, user_id: str) -> List[Reminder]:
        """Get all active reminders for a user."""
        if not self.session:
            async with self as agent:
                return await agent.get_user_reminders(user_id)

        # In a real implementation, this would query the database
        # For now, return empty list
        return []

    async def update_reminder(
        self,
        reminder_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update an existing reminder."""
        if not self.session:
            async with self as agent:
                return await agent.update_reminder(reminder_id, updates)

        # In a real implementation, this would update the database
        return True

    async def delete_reminder(self, reminder_id: str) -> bool:
        """Delete a reminder."""
        if not self.session:
            async with self as agent:
                return await agent.delete_reminder(reminder_id)

        # In a real implementation, this would delete from database
        return True

    async def generate_goal_reminders(self, user_id: str) -> List[Reminder]:
        """Generate reminders based on user's goals."""
        if not self.session:
            async with self as agent:
                return await agent.generate_goal_reminders(user_id)

        # Get user's goals
        from sqlalchemy import select
        goals_query = await self.session.execute(
            select(Goal).filter(
                and_(Goal.user_id == user_id, Goal.status == 'active')
            )
        )
        goals = goals_query.scalars().all()

        reminders = []

        for goal in goals:
            # Goal deadline reminder
            if goal.target_date:
                days_until_deadline = (
                    goal.target_date - datetime.now(timezone.utc)
                ).days

                if days_until_deadline <= 7 and days_until_deadline > 0:
                    reminder = Reminder(
                        user_id=user_id,
                        title=f"Goal Deadline: {goal.title}",
                        message=(
                            f"Your goal '{goal.title}' is due in "
                            f"{days_until_deadline} days. Keep pushing!"
                        ),
                        reminder_type=ReminderType.GOAL_DEADLINE,
                        frequency=ReminderFrequency.ONCE,
                        scheduled_time=goal.target_date - timedelta(days=1),
                        goal_id=str(goal.id)
                    )
                    reminders.append(reminder)

                elif days_until_deadline < 0:
                    reminder = Reminder(
                        user_id=user_id,
                        title=f"Overdue Goal: {goal.title}",
                        message=(
                            f"Your goal '{goal.title}' is overdue. "
                            "Let's get back on track!"
                        ),
                        reminder_type=ReminderType.GOAL_DEADLINE,
                        frequency=ReminderFrequency.DAILY,
                        scheduled_time=(
                            datetime.now(timezone.utc) + timedelta(hours=9)
                        ),  # 9 AM tomorrow
                        goal_id=str(goal.id)
                    )
                    reminders.append(reminder)

        return reminders

    async def generate_daily_checkins(self, user_id: str) -> List[Reminder]:
        """Generate daily check-in reminders."""
        if not self.session:
            async with self as agent:
                return await agent.generate_daily_checkins(user_id)

        # Get user's preferred check-in time (default to 8 AM)
        checkin_hour = 8

        # Create daily check-in reminder
        tomorrow = datetime.now(timezone.utc) + timedelta(days=1)
        checkin_time = tomorrow.replace(
            hour=checkin_hour, minute=0, second=0, microsecond=0
        )

        reminder = Reminder(
            user_id=user_id,
            title="Daily Check-in",
            message=(
                "Good morning! How are you feeling about your goals today? "
                "Let's review your progress and plan ahead."
            ),
            reminder_type=ReminderType.DAILY_CHECKIN,
            frequency=ReminderFrequency.DAILY,
            scheduled_time=checkin_time
        )

        return [reminder]

    async def generate_motivational_reminders(
        self,
        user_id: str
    ) -> List[Reminder]:
        """Generate motivational reminders based on user progress."""
        if not self.session:
            async with self as agent:
                return await agent.generate_motivational_reminders(user_id)

        # Get user's recent progress
        from .progress_tracker import AccountabilityAgent

        async with AccountabilityAgent() as progress_agent:
            metrics = await progress_agent.get_progress_metrics(user_id)

        reminders = []

        # Streak maintenance reminder
        if metrics.streak_days > 0 and metrics.streak_days < 7:
            reminder = Reminder(
                user_id=user_id,
                title="Keep Your Streak Going!",
                message=(
                    f"You're on a {metrics.streak_days}-day streak! "
                    "Don't break it today. You've got this! 🔥"
                ),
                reminder_type=ReminderType.STREAK_MAINTENANCE,
                frequency=ReminderFrequency.DAILY,
                scheduled_time=(
                    datetime.now(timezone.utc) + timedelta(hours=18)
                ),  # 6 PM
            )
            reminders.append(reminder)

        # Low progress motivation
        if metrics.completion_rate < 50:
            reminder = Reminder(
                user_id=user_id,
                title="You've Got This!",
                message=(
                    "Remember why you started. Every small step counts. "
                    "Let's make today count! 💪"
                ),
                reminder_type=ReminderType.MOTIVATIONAL,
                frequency=ReminderFrequency.DAILY,
                scheduled_time=(
                    datetime.now(timezone.utc) + timedelta(hours=12)
                ),  # Noon
            )
            reminders.append(reminder)

        # High achievement celebration
        if metrics.completion_rate > 80 and metrics.streak_days >= 7:
            reminder = Reminder(
                user_id=user_id,
                title="Amazing Progress!",
                message=(
                    f"Wow! You're crushing it with an "
                    f"{metrics.completion_rate:.1f}% completion rate and "
                    f"{metrics.streak_days}-day streak! 🌟"
                ),
                reminder_type=ReminderType.MOTIVATIONAL,
                frequency=ReminderFrequency.WEEKLY,
                scheduled_time=datetime.now(timezone.utc) + timedelta(days=7)
            )
            reminders.append(reminder)

        return reminders

    async def generate_progress_reminders(
        self,
        user_id: str
    ) -> List[Reminder]:
        """Generate progress update reminders."""
        if not self.session:
            async with self as agent:
                return await agent.generate_progress_reminders(user_id)

        # Weekly progress review
        next_sunday = self._get_next_weekday(
            datetime.now(timezone.utc), 6
        )  # Sunday
        progress_time = next_sunday.replace(
            hour=10, minute=0, second=0, microsecond=0
        )

        reminder = Reminder(
            user_id=user_id,
            title="Weekly Progress Review",
            message=(
                "Time for your weekly progress review! Let's see how far "
                "you've come and plan for the week ahead."
            ),
            reminder_type=ReminderType.PROGRESS_UPDATE,
            frequency=ReminderFrequency.WEEKLY,
            scheduled_time=progress_time
        )

        return [reminder]

    async def send_pending_reminders(self) -> Dict[str, int]:
        """Send all pending reminders that are due."""
        if not self.session:
            async with self as agent:
                return await agent.send_pending_reminders()

        # In a real implementation, this would query for pending reminders
        # For now, return empty stats
        return {
            "sent": 0,
            "failed": 0,
            "skipped": 0
        }

    async def send_reminder(self, reminder: Reminder) -> bool:
        """Send a specific reminder via the appropriate platform."""
        if not reminder.platform_id:
            return False

        message = f"🔔 {reminder.title}\n\n{reminder.message}"

        try:
            if reminder.platform == "telegram" and self.telegram_bot:
                await self.telegram_bot.send_message(
                    reminder.platform_id, message
                )
            else:
                # For other platforms, log the reminder
                print(
                    f"Reminder would be sent to {reminder.platform}: {message}"
                )
                return False

            # Update reminder tracking
            reminder.last_sent = datetime.now(timezone.utc)
            reminder.send_count += 1
            reminder.next_send = self._calculate_next_send_time(reminder)

            return True

        except Exception as e:
            print(f"Failed to send reminder: {e}")
            return False

    def _calculate_next_send_time(self, reminder: Reminder) -> datetime:
        """Calculate the next send time based on frequency."""
        if reminder.frequency == ReminderFrequency.ONCE:
            return reminder.scheduled_time
        elif reminder.frequency == ReminderFrequency.DAILY:
            return reminder.scheduled_time + timedelta(days=1)
        elif reminder.frequency == ReminderFrequency.WEEKLY:
            return reminder.scheduled_time + timedelta(weeks=1)
        elif reminder.frequency == ReminderFrequency.MONTHLY:
            # Add one month (approximately)
            next_month = reminder.scheduled_time.month + 1
            next_year = reminder.scheduled_time.year
            if next_month > 12:
                next_month = 1
                next_year += 1
            return reminder.scheduled_time.replace(
                year=next_year, month=next_month
            )
        else:
            return reminder.scheduled_time

    def _get_next_weekday(
        self,
        start_date: datetime,
        weekday: int
    ) -> datetime:
        """Get the next occurrence of a specific weekday
        (0=Monday, 6=Sunday)."""
        days_ahead = (weekday - start_date.weekday()) % 7
        if days_ahead == 0:
            days_ahead = 7
        return start_date + timedelta(days=days_ahead)

    async def get_reminder_stats(self, user_id: str) -> Dict[str, Any]:
        """Get reminder statistics for a user."""
        if not self.session:
            async with self as agent:
                return await agent.get_reminder_stats(user_id)

        # Get user's reminders
        reminders = await self.get_user_reminders(user_id)

        stats = {
            "total_reminders": len(reminders),
            "active_reminders": len([r for r in reminders if r.is_active]),
            "reminders_by_type": defaultdict(int),
            "reminders_by_frequency": defaultdict(int),
            "upcoming_reminders": []
        }

        now = datetime.now(timezone.utc)

        for reminder in reminders:
            if reminder.is_active:
                stats["reminders_by_type"][reminder.reminder_type.value] += 1
                stats["reminders_by_frequency"][reminder.frequency.value] += 1

                # Add upcoming reminders (next 24 hours)
                if (reminder.next_send and
                    reminder.next_send > now and
                    reminder.next_send <= now + timedelta(hours=24)):
                    stats["upcoming_reminders"].append({
                        "id": reminder.id,
                        "title": reminder.title,
                        "next_send": reminder.next_send.isoformat(),
                        "type": reminder.reminder_type.value
                    })

        return dict(stats)

    async def schedule_smart_reminders(self, user_id: str) -> List[str]:
        """Automatically schedule smart reminders based on user
        behavior and goals."""
        if not self.session:
            async with self as agent:
                return await agent.schedule_smart_reminders(user_id)

        reminder_ids = []

        # Generate different types of reminders
        goal_reminders = await self.generate_goal_reminders(user_id)
        daily_checkins = await self.generate_daily_checkins(user_id)
        motivational_reminders = (
            await self.generate_motivational_reminders(user_id)
        )
        progress_reminders = await self.generate_progress_reminders(user_id)

        all_reminders = (
            goal_reminders + daily_checkins +
            motivational_reminders + progress_reminders
        )

        # Create each reminder and collect IDs
        for reminder in all_reminders:
            try:
                reminder_id = await self.create_reminder(reminder)
                reminder_ids.append(reminder_id)
            except Exception as e:
                print(f"Failed to create reminder: {e}")
                continue

        return reminder_ids
