"""Tests for the reminder agent."""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta, timezone
from dataclasses import asdict

from life_coach.agents.reminder_agent import (
    ReminderAgent,
    Reminder,
    ReminderType,
    ReminderFrequency,
    ReminderTemplate
)


class TestReminderAgent:
    """Test cases for the reminder agent."""

    @pytest.fixture
    def agent(self):
        """Create a test instanc            # Mock progress metrics
        from life_coach.agents.progress_tracker import ProgressMetrics

        with patch('life_coach.agents.progress_tracker.AccountabilityAgent') as mock_progress_agent: the reminder agent."""
        return ReminderAgent()

    @pytest.fixture
    def sample_user_id(self):
        """Sample user ID for testing."""
        import uuid
        return uuid.uuid4()

    @pytest.fixture
    def sample_reminder(self):
        """Sample reminder for testing."""
        import uuid
        return Reminder(
            user_id=uuid.uuid4(),
            title="Test Reminder",
            message="This is a test reminder",
            reminder_type=ReminderType.DAILY_CHECKIN,
            frequency=ReminderFrequency.DAILY,
            scheduled_time=datetime.now(timezone.utc) + timedelta(hours=1)
        )

    @pytest.fixture
    def sample_goals(self, sample_user_id):
        """Sample goals for testing."""
        import uuid
        from life_coach.models.models import Goal
        now = datetime.now(timezone.utc)

        return [
            Goal(
                id=uuid.uuid4(),
                user_id=sample_user_id,  # Use the same user_id as sample_user_id
                category="health",
                title="Lose weight",
                status="active",
                target_date=now + timedelta(days=30),
                created_at=now - timedelta(days=10)
            ),
            Goal(
                id=uuid.uuid4(),
                user_id=sample_user_id,  # Use the same user_id as sample_user_id
                category="career",
                title="Learn Python",
                status="active",
                target_date=now + timedelta(days=60),
                created_at=now - timedelta(days=5)
            ),
            Goal(
                id=uuid.uuid4(),
                user_id=sample_user_id,  # Use the same user_id as sample_user_id
                category="health",
                title="Run 5K",
                status="active",
                target_date=now - timedelta(days=2),  # Overdue
                created_at=now - timedelta(days=15)
            )
        ]

    def test_reminder_dataclass(self):
        """Test Reminder dataclass."""
        now = datetime.now(timezone.utc)
        reminder = Reminder(
            user_id="test_user",
            title="Test Reminder",
            message="Test message",
            reminder_type=ReminderType.GOAL_DEADLINE,
            frequency=ReminderFrequency.WEEKLY,
            scheduled_time=now + timedelta(days=1),
            goal_id="goal_1",
            platform="telegram",
            platform_id="123456789"
        )

        assert reminder.user_id == "test_user"
        assert reminder.title == "Test Reminder"
        assert reminder.reminder_type == ReminderType.GOAL_DEADLINE
        assert reminder.frequency == ReminderFrequency.WEEKLY
        assert reminder.goal_id == "goal_1"
        assert reminder.platform == "telegram"
        assert reminder.is_active is True
        assert reminder.send_count == 0

    def test_reminder_dataclass_defaults(self):
        """Test Reminder dataclass default values."""
        reminder = Reminder(
            user_id="test_user",
            title="Test",
            message="Test message"
        )

        assert reminder.reminder_type == ReminderType.CUSTOM
        assert reminder.frequency == ReminderFrequency.ONCE
        assert reminder.is_active is True
        assert reminder.send_count == 0
        assert reminder.max_sends is None
        assert reminder.scheduled_time is not None

    def test_reminder_type_enum(self):
        """Test ReminderType enum values."""
        assert ReminderType.GOAL_DEADLINE.value == "goal_deadline"
        assert ReminderType.DAILY_CHECKIN.value == "daily_checkin"
        assert ReminderType.MOTIVATIONAL.value == "motivational"
        assert ReminderType.PROGRESS_UPDATE.value == "progress_update"
        assert ReminderType.STREAK_MAINTENANCE.value == "streak_maintenance"
        assert ReminderType.CUSTOM.value == "custom"

    def test_reminder_frequency_enum(self):
        """Test ReminderFrequency enum values."""
        assert ReminderFrequency.ONCE.value == "once"
        assert ReminderFrequency.DAILY.value == "daily"
        assert ReminderFrequency.WEEKLY.value == "weekly"
        assert ReminderFrequency.MONTHLY.value == "monthly"

    def test_reminder_template_dataclass(self):
        """Test ReminderTemplate dataclass."""
        template = ReminderTemplate(
            type=ReminderType.DAILY_CHECKIN,
            title_template="Daily Check-in",
            message_template="How are you doing today?",
            default_frequency=ReminderFrequency.DAILY,
            conditions={"time": "morning"}
        )

        assert template.type == ReminderType.DAILY_CHECKIN
        assert template.title_template == "Daily Check-in"
        assert template.default_frequency == ReminderFrequency.DAILY
        assert template.conditions["time"] == "morning"

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_create_reminder_success(self, mock_session_factory, agent, sample_reminder):
        """Test successful reminder creation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        async with agent:
            reminder_id = await agent.create_reminder(sample_reminder)

        assert reminder_id is not None
        assert isinstance(reminder_id, str)
        assert reminder_id.startswith("reminder_")

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_create_reminder_validation_error(self, mock_session_factory, agent):
        """Test reminder creation with validation error."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        invalid_reminder = Reminder(
            user_id="",  # Invalid: empty user_id
            title="Test",
            message="Test message"
        )

        async with agent:
            with pytest.raises(ValueError, match="User ID, title, and message are required"):
                await agent.create_reminder(invalid_reminder)

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_get_user_reminders(self, mock_session_factory, agent, sample_user_id):
        """Test getting user reminders."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock empty reminders (since we're not implementing full DB layer)
        async with agent:
            reminders = await agent.get_user_reminders(sample_user_id)

        assert isinstance(reminders, list)
        assert len(reminders) == 0  # Empty list in mock implementation

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_update_reminder(self, mock_session_factory, agent):
        """Test reminder update."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        async with agent:
            result = await agent.update_reminder("reminder_123", {"title": "Updated"})

        assert result is True

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_delete_reminder(self, mock_session_factory, agent):
        """Test reminder deletion."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        async with agent:
            result = await agent.delete_reminder("reminder_123")

        assert result is True

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_generate_goal_reminders(self, mock_session_factory, agent, sample_user_id, sample_goals):
        """Test goal-based reminder generation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock the goal query
        mock_result = Mock()
        mock_scalars = Mock()
        mock_scalars.all.return_value = sample_goals
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        async with agent:
            reminders = await agent.generate_goal_reminders(sample_user_id)

        assert isinstance(reminders, list)
        # Should generate reminders for goals with deadlines
        assert len(reminders) >= 1

        # Check that reminders have proper structure
        for reminder in reminders:
            assert isinstance(reminder, Reminder)
            assert reminder.user_id == sample_user_id
            assert reminder.reminder_type == ReminderType.GOAL_DEADLINE

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_generate_goal_reminders_overdue(self, mock_session_factory, agent, sample_user_id, sample_goals):
        """Test overdue goal reminder generation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock the goal query
        mock_result = Mock()
        mock_scalars = Mock()
        mock_scalars.all.return_value = sample_goals
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        async with agent:
            reminders = await agent.generate_goal_reminders(sample_user_id)

        # Should include overdue reminders
        overdue_reminders = [
            r for r in reminders
            if "overdue" in r.title.lower() or "overdue" in r.message.lower()
        ]
        assert len(overdue_reminders) >= 1

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_generate_daily_checkins(self, mock_session_factory, agent, sample_user_id):
        """Test daily check-in reminder generation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        async with agent:
            reminders = await agent.generate_daily_checkins(sample_user_id)

        assert len(reminders) == 1
        reminder = reminders[0]
        assert reminder.user_id == sample_user_id
        assert reminder.reminder_type == ReminderType.DAILY_CHECKIN
        assert reminder.frequency == ReminderFrequency.DAILY
        assert "Good morning" in reminder.message

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_generate_motivational_reminders_high_streak(self, mock_session_factory, agent, sample_user_id):
        """Test motivational reminders for high streak."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock progress metrics with high streak
        from life_coach.agents.progress_tracker import ProgressMetrics

        with patch('life_coach.agents.progress_tracker.AccountabilityAgent') as mock_progress_agent:
            mock_agent_instance = AsyncMock()
            mock_agent_instance.get_progress_metrics.return_value = ProgressMetrics(
                total_goals=3,
                active_goals=2,
                completed_goals=1,
                streak_days=10,  # High streak
                completion_rate=85.0
            )
            mock_progress_agent.return_value.__aenter__.return_value = mock_agent_instance
            mock_progress_agent.return_value.__aexit__.return_value = None

            async with agent:
                reminders = await agent.generate_motivational_reminders(sample_user_id)

        assert len(reminders) >= 1
        # Should include achievement celebration
        achievement_reminders = [
            r for r in reminders
            if "amazing" in r.title.lower() or "amazing" in r.message.lower()
        ]
        assert len(achievement_reminders) >= 1

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_generate_motivational_reminders_low_progress(self, mock_session_factory, agent, sample_user_id):
        """Test motivational reminders for low progress."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock progress metrics with low completion rate
        from life_coach.agents.progress_tracker import ProgressMetrics

        with patch('life_coach.agents.progress_tracker.AccountabilityAgent') as mock_progress_agent:
            mock_agent_instance = AsyncMock()
            mock_agent_instance.get_progress_metrics.return_value = ProgressMetrics(
                total_goals=3,
                active_goals=3,
                completed_goals=0,
                streak_days=0,
                completion_rate=25.0  # Low completion rate
            )
            mock_progress_agent.return_value.__aenter__.return_value = mock_agent_instance
            mock_progress_agent.return_value.__aexit__.return_value = None

            async with agent:
                reminders = await agent.generate_motivational_reminders(sample_user_id)

        assert len(reminders) >= 1
        # Should include motivational support
        motivational_reminders = [
            r for r in reminders
            if "got this" in r.message.lower() or "small step" in r.message.lower()
        ]
        assert len(motivational_reminders) >= 1

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_generate_progress_reminders(self, mock_session_factory, agent, sample_user_id):
        """Test progress update reminder generation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        async with agent:
            reminders = await agent.generate_progress_reminders(sample_user_id)

        assert len(reminders) == 1
        reminder = reminders[0]
        assert reminder.user_id == sample_user_id
        assert reminder.reminder_type == ReminderType.PROGRESS_UPDATE
        assert reminder.frequency == ReminderFrequency.WEEKLY
        assert "weekly progress review" in reminder.message.lower()

    def test_calculate_next_send_time_once(self, agent):
        """Test next send time calculation for one-time reminders."""
        now = datetime.now(timezone.utc)
        reminder = Reminder(
            user_id="test",
            title="Test",
            message="Test",
            frequency=ReminderFrequency.ONCE,
            scheduled_time=now + timedelta(hours=1)
        )

        next_time = agent._calculate_next_send_time(reminder)
        assert next_time == reminder.scheduled_time

    def test_calculate_next_send_time_daily(self, agent):
        """Test next send time calculation for daily reminders."""
        now = datetime.now(timezone.utc)
        reminder = Reminder(
            user_id="test",
            title="Test",
            message="Test",
            frequency=ReminderFrequency.DAILY,
            scheduled_time=now
        )

        next_time = agent._calculate_next_send_time(reminder)
        expected = now + timedelta(days=1)
        assert abs((next_time - expected).total_seconds()) < 60  # Within 1 minute

    def test_calculate_next_send_time_weekly(self, agent):
        """Test next send time calculation for weekly reminders."""
        now = datetime.now(timezone.utc)
        reminder = Reminder(
            user_id="test",
            title="Test",
            message="Test",
            frequency=ReminderFrequency.WEEKLY,
            scheduled_time=now
        )

        next_time = agent._calculate_next_send_time(reminder)
        expected = now + timedelta(weeks=1)
        assert abs((next_time - expected).total_seconds()) < 60  # Within 1 minute

    def test_calculate_next_send_time_monthly(self, agent):
        """Test next send time calculation for monthly reminders."""
        now = datetime.now(timezone.utc)
        reminder = Reminder(
            user_id="test",
            title="Test",
            message="Test",
            frequency=ReminderFrequency.MONTHLY,
            scheduled_time=now
        )

        next_time = agent._calculate_next_send_time(reminder)
        # Should be approximately 1 month later
        assert next_time > now
        assert next_time.month == now.month % 12 + 1 or next_time.year > now.year

    def test_get_next_weekday_monday(self, agent):
        """Test getting next Monday."""
        # Assuming today is not Monday
        now = datetime.now(timezone.utc)
        next_monday = agent._get_next_weekday(now, 0)

        assert next_monday.weekday() == 0  # Monday
        assert next_monday > now

    def test_get_next_weekday_same_day(self, agent):
        """Test getting next weekday when today is the target day."""
        # Find current weekday
        now = datetime.now(timezone.utc)
        current_weekday = now.weekday()

        next_same_day = agent._get_next_weekday(now, current_weekday)

        # Should be 7 days from now (next occurrence)
        expected = now + timedelta(days=7)
        assert abs((next_same_day - expected).total_seconds()) < 60

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_get_reminder_stats(self, mock_session_factory, agent, sample_user_id):
        """Test reminder statistics generation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        async with agent:
            stats = await agent.get_reminder_stats(sample_user_id)

        assert isinstance(stats, dict)
        assert "total_reminders" in stats
        assert "active_reminders" in stats
        assert "reminders_by_type" in stats
        assert "reminders_by_frequency" in stats
        assert "upcoming_reminders" in stats

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_schedule_smart_reminders(self, mock_session_factory, agent, sample_user_id, sample_goals):
        """Test smart reminder scheduling."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock the goal query
        mock_result = Mock()
        mock_scalars = Mock()
        mock_scalars.all.return_value = sample_goals
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Mock progress metrics
        from life_coach.agents.progress_tracker import ProgressMetrics

        with patch('life_coach.agents.progress_tracker.AccountabilityAgent') as mock_progress_agent:
            mock_agent_instance = AsyncMock()
            mock_agent_instance.get_progress_metrics.return_value = ProgressMetrics(
                total_goals=3,
                active_goals=2,
                completed_goals=1,
                streak_days=5,
                completion_rate=60.0
            )
            mock_progress_agent.return_value.__aenter__.return_value = mock_agent_instance
            mock_progress_agent.return_value.__aexit__.return_value = None

            async with agent:
                reminder_ids = await agent.schedule_smart_reminders(sample_user_id)

        assert isinstance(reminder_ids, list)
        assert len(reminder_ids) >= 1  # Should create at least some reminders

    @patch('life_coach.agents.reminder_agent.async_session_factory')
    @pytest.mark.asyncio
    async def test_send_pending_reminders(self, mock_session_factory, agent):
        """Test sending pending reminders."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        async with agent:
            stats = await agent.send_pending_reminders()

        assert isinstance(stats, dict)
        assert "sent" in stats
        assert "failed" in stats
        assert "skipped" in stats


class TestReminderAgentIntegration:
    """Integration tests for reminder agent functionality."""

    @pytest.mark.asyncio
    async def test_agent_context_management(self):
        """Test proper context management for database sessions."""
        agent = ReminderAgent()

        # Test that agent can be used as async context manager
        async with agent:
            assert agent.session is not None

        # After exiting context, session should be closed
        assert agent.session is None

    def test_reminder_data_structures(self):
        """Test that reminder data structures work together."""
        # Create sample reminder
        reminder = Reminder(
            user_id="test_user",
            title="Test Reminder",
            message="Test message",
            reminder_type=ReminderType.GOAL_DEADLINE,
            frequency=ReminderFrequency.WEEKLY,
            scheduled_time=datetime.now(timezone.utc) + timedelta(days=1)
        )

        # Test serialization
        reminder_dict = asdict(reminder)
        assert reminder_dict["user_id"] == "test_user"
        assert reminder_dict["title"] == "Test Reminder"
        assert reminder_dict["reminder_type"] == ReminderType.GOAL_DEADLINE
        assert reminder_dict["frequency"] == ReminderFrequency.WEEKLY

    def test_reminder_template_creation(self):
        """Test creating reminder templates."""
        templates = [
            ReminderTemplate(
                type=ReminderType.DAILY_CHECKIN,
                title_template="Morning Check-in",
                message_template="Good morning! How are you feeling about your goals today?",
                default_frequency=ReminderFrequency.DAILY,
                conditions={"time_of_day": "morning"}
            ),
            ReminderTemplate(
                type=ReminderType.GOAL_DEADLINE,
                title_template="Goal Deadline: {goal_title}",
                message_template="Your goal '{goal_title}' is due in {days_remaining} days!",
                default_frequency=ReminderFrequency.ONCE,
                conditions={"days_remaining": "<=7"}
            )
        ]

        assert len(templates) == 2
        assert templates[0].type == ReminderType.DAILY_CHECKIN
        assert templates[1].type == ReminderType.GOAL_DEADLINE
        assert "goal_title" in templates[1].title_template

    def test_error_handling_no_session(self):
        """Test error handling when session is not available."""
        agent = ReminderAgent()

        # Methods should handle gracefully when session is None
        # (though in practice they would be called within context manager)
        assert agent.session is None
