"""Tests for the progress tracker agent."""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta, timezone
from dataclasses import asdict

from life_coach.agents.progress_tracker import (
    AccountabilityAgent,
    ProgressMetrics,
    GoalProgress,
    TrendAnalysis
)


class TestAccountabilityAgent:
    """Test cases for the accountability agent."""

    @pytest.fixture
    def agent(self):
        """Create a test instance of the accountability agent."""
        return AccountabilityAgent()

    @pytest.fixture
    def sample_user_id(self):
        """Sample user ID for testing."""
        return "test_user_123"

    @pytest.fixture
    def sample_goals(self):
        """Sample goals for testing."""
        from life_coach.models.models import Goal
        now = datetime.now(timezone.utc)

        return [
            Goal(
                id="goal_1",
                user_id="test_user_123",
                category="health",
                title="Lose 10 pounds",
                status="active",
                target_date=now + timedelta(days=30),
                created_at=now - timedelta(days=10)
            ),
            Goal(
                id="goal_2",
                user_id="test_user_123",
                category="career",
                title="Learn Python",
                status="completed",
                target_date=now + timedelta(days=60),
                created_at=now - timedelta(days=20)
            ),
            Goal(
                id="goal_3",
                user_id="test_user_123",
                category="health",
                title="Run 5K",
                status="active",
                target_date=now - timedelta(days=5),  # Overdue
                created_at=now - timedelta(days=15)
            )
        ]

    def test_progress_metrics_dataclass(self):
        """Test ProgressMetrics dataclass."""
        metrics = ProgressMetrics(
            total_goals=5,
            active_goals=3,
            completed_goals=2,
            overdue_goals=1,
            completion_rate=40.0,
            average_completion_time=45.5,
            streak_days=7,
            weekly_completion_rate=60.0,
            monthly_completion_rate=50.0,
            goal_categories={"health": 2, "career": 1}
        )

        assert metrics.total_goals == 5
        assert metrics.streak_days == 7
        assert metrics.goal_categories["health"] == 2

    def test_goal_progress_dataclass(self):
        """Test GoalProgress dataclass."""
        now = datetime.now(timezone.utc)
        progress = GoalProgress(
            goal_id="goal_1",
            title="Test Goal",
            category="health",
            status="active",
            created_at=now - timedelta(days=10),
            target_date=now + timedelta(days=20),
            days_remaining=20,
            completion_percentage=75.0,
            tasks_completed=15,
            total_tasks=20,
            last_activity=now - timedelta(days=1),
            streak_days=5,
            weekly_progress=[
                {"date": "2024-01-01", "completion_rate": 80.0,
                 "tasks_completed": 4, "total_tasks": 5}
            ],
            blockers=["Time constraints"],
            achievements=["Consistent progress"]
        )

        assert progress.goal_id == "goal_1"
        assert progress.completion_percentage == pytest.approx(75.0, abs=0.01)
        assert len(progress.weekly_progress) == 1
        assert progress.blockers[0] == "Time constraints"

    def test_trend_analysis_dataclass(self):
        """Test TrendAnalysis dataclass."""
        analysis = TrendAnalysis(
            overall_trend="improving",
            weekly_trend=[50.0, 60.0, 70.0],
            monthly_trend=[45.0, 55.0, 65.0],
            peak_performance_days=["Monday", "Wednesday"],
            low_performance_days=["Friday", "Sunday"],
            consistency_score=75.0,
            recommendations=[
                "Schedule important tasks on Mondays",
                "Take breaks on Fridays"
            ]
        )

        assert analysis.overall_trend == "improving"
        assert analysis.consistency_score == pytest.approx(75.0, abs=0.01)
        assert len(analysis.recommendations) == 2

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_get_progress_metrics(self, mock_session_factory, agent, sample_user_id, sample_goals):
        """Test progress metrics calculation."""
        # Mock the database session
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Create mock DailyPlan objects for streak calculation
        from datetime import datetime, timezone
        mock_daily_plans = []
        now = datetime.now(timezone.utc)
        for i in range(5):  # 5-day streak
            mock_plan = Mock()
            mock_plan.plan_date = (now - timedelta(days=i)).date()
            mock_plan.tasks = ["task1", "task2"]
            mock_plan.completed_tasks = ["task1", "task2"]  # 100% completion
            mock_daily_plans.append(mock_plan)

        # Mock different queries based on what is being executed
        def mock_execute(query):
            query_str = str(query)
            if "goals" in query_str and "user_id" in query_str:  # Goal query
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = sample_goals
                mock_result.scalars.return_value = mock_scalars
                return mock_result
            elif "daily_plans" in query_str:  # DailyPlan query for streak
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = mock_daily_plans
                mock_result.scalars.return_value = mock_scalars
                return mock_result
            else:
                # Default mock for other queries
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = []
                mock_result.scalars.return_value = mock_scalars
                return mock_result

        mock_session.execute.side_effect = mock_execute

        async with agent:
            metrics = await agent.get_progress_metrics(sample_user_id)

        assert isinstance(metrics, ProgressMetrics)
        assert metrics.total_goals == 3
        assert metrics.active_goals == 2
        assert metrics.completed_goals == 1
        assert metrics.overdue_goals == 1

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_get_goal_progress(self, mock_session_factory, agent, sample_user_id, sample_goals):
        """Test goal progress retrieval."""
        # Mock the database session
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Create mock DailyPlan objects for goal progress calculation
        from datetime import datetime, timezone
        mock_daily_plans = []
        now = datetime.now(timezone.utc)
        for i in range(7):  # 7 days of plans
            mock_plan = Mock()
            mock_plan.plan_date = (now - timedelta(days=i)).date()
            mock_plan.tasks = ["task1", "task2", "task3"]
            mock_plan.completed_tasks = ["task1", "task2"]  # 2/3 complete
            mock_plan.created_at = now - timedelta(days=i)
            mock_daily_plans.append(mock_plan)

        # Mock different queries based on what is being executed
        def mock_execute(query):
            query_str = str(query)
            if "goals" in query_str and "user_id" in query_str:  # Goal query
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = sample_goals
                mock_result.scalars.return_value = mock_scalars
                return mock_result
            elif "daily_plans" in query_str:  # DailyPlan query
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = mock_daily_plans
                mock_result.scalars.return_value = mock_scalars
                return mock_result
            else:
                # Default mock for other queries
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = []
                mock_result.scalars.return_value = mock_scalars
                return mock_result

        mock_session.execute.side_effect = mock_execute

        async with agent:
            progress_list = await agent.get_goal_progress(sample_user_id)

        assert len(progress_list) == 3
        assert all(isinstance(p, GoalProgress) for p in progress_list)
        assert progress_list[0].goal_id == "goal_1"
        assert progress_list[1].status == "completed"

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_get_goal_progress_specific_goal(self, mock_session_factory, agent, sample_user_id, sample_goals):
        """Test goal progress for specific goal."""
        # Mock the database session
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Create mock DailyPlan objects for goal progress calculation
        from datetime import datetime, timezone
        mock_daily_plans = []
        now = datetime.now(timezone.utc)
        for i in range(7):  # 7 days of plans
            mock_plan = Mock()
            mock_plan.plan_date = (now - timedelta(days=i)).date()
            mock_plan.tasks = ["task1", "task2", "task3"]
            mock_plan.completed_tasks = ["task1", "task2"]  # 2/3 complete
            mock_plan.created_at = now - timedelta(days=i)
            mock_daily_plans.append(mock_plan)

        # Mock different queries based on what is being executed
        def mock_execute(query):
            query_str = str(query)
            if "goals" in query_str and "user_id" in query_str:  # Goal query
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = [sample_goals[0]]  # Only first goal
                mock_result.scalars.return_value = mock_scalars
                return mock_result
            elif "daily_plans" in query_str:  # DailyPlan query
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = mock_daily_plans
                mock_result.scalars.return_value = mock_scalars
                return mock_result
            else:
                # Default mock for other queries
                mock_result = Mock()
                mock_scalars = Mock()
                mock_scalars.all.return_value = []
                mock_result.scalars.return_value = mock_scalars
                return mock_result

        mock_session.execute.side_effect = mock_execute

        async with agent:
            progress_list = await agent.get_goal_progress(sample_user_id, "goal_1")

        assert len(progress_list) == 1
        assert progress_list[0].goal_id == "goal_1"

    def test_build_weekly_progress_data(self, agent):
        """Test building weekly progress data."""
        from life_coach.models.models import DailyPlan
        now = datetime.now(timezone.utc)

        plans = [
            DailyPlan(
                id="plan_1",
                user_id="test_user",
                goal_id="goal_1",
                plan_date=(now - timedelta(days=2)).date(),
                tasks=["task1", "task2", "task3"],
                completed_tasks=["task1", "task2"],
                created_at=now - timedelta(days=2)
            ),
            DailyPlan(
                id="plan_2",
                user_id="test_user",
                goal_id="goal_1",
                plan_date=(now - timedelta(days=1)).date(),
                tasks=["task1", "task2"],
                completed_tasks=["task1"],
                created_at=now - timedelta(days=1)
            )
        ]

        weekly_data = agent._build_weekly_progress_data(plans)

        assert len(weekly_data) == 2
        assert weekly_data[0]["completion_rate"] == pytest.approx(
            66.67, abs=0.01
        )
        assert weekly_data[1]["completion_rate"] == pytest.approx(
            50.0, abs=0.01
        )

    def test_analyze_goal_performance_good(self, agent):
        """Test goal performance analysis for good progress."""
        blockers, achievements = agent._analyze_goal_performance(85.0, 10)

        assert "Excellent progress on this goal" in achievements
        assert len(blockers) == 0

    def test_analyze_goal_performance_poor(self, agent):
        """Test goal performance analysis for poor progress."""
        blockers, achievements = agent._analyze_goal_performance(30.0, 3)

        assert "Low progress with approaching deadline" in blockers
        assert len(achievements) == 0

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_get_trend_analysis(self, mock_session_factory, agent, sample_user_id):
        """Test trend analysis generation."""
        # Mock daily completion rates that show clear improvement
        daily_rates = [50.0, 52.0, 48.0, 55.0, 53.0, 57.0, 60.0] * 2 + [65.0, 68.0, 62.0, 70.0, 67.0, 72.0, 75.0]  # 28 days with improvement

        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock the daily rates method
        with patch.object(agent, '_get_daily_completion_rates',
                         return_value=daily_rates):
            with patch.object(agent, '_analyze_day_performance',
                             return_value=(["Monday"], ["Friday"])):
                async with agent:
                    analysis = await agent.get_trend_analysis(sample_user_id)

        assert isinstance(analysis, TrendAnalysis)
        assert analysis.overall_trend == "improving"
        assert len(analysis.weekly_trend) > 0
        assert analysis.consistency_score >= 0
        assert analysis.consistency_score <= 100

    def test_calculate_overall_trend_improving(self, agent):
        """Test overall trend calculation for improving trend."""
        # Create data that shows clear improvement: recent week higher than previous
        daily_rates = [60.0, 62.0, 58.0, 65.0, 63.0, 67.0, 70.0] * 2 + [75.0, 78.0, 72.0, 80.0, 77.0, 82.0, 85.0]
        trend = agent._calculate_overall_trend(daily_rates)

        assert trend == "improving"

    def test_calculate_overall_trend_declining(self, agent):
        """Test overall trend calculation for declining trend."""
        # Create data that shows clear decline: recent week lower than previous
        daily_rates = [85.0, 82.0, 88.0, 80.0, 83.0, 78.0, 75.0] * 2 + [70.0, 67.0, 72.0, 65.0, 68.0, 63.0, 60.0]
        trend = agent._calculate_overall_trend(daily_rates)

        assert trend == "declining"

    def test_calculate_overall_trend_stable(self, agent):
        """Test overall trend calculation for stable trend."""
        daily_rates = [70.0, 72.0, 68.0, 71.0, 69.0, 73.0, 70.0] * 2
        trend = agent._calculate_overall_trend(daily_rates)

        assert trend == "stable"

    def test_calculate_overall_trend_insufficient_data(self, agent):
        """Test overall trend calculation with insufficient data."""
        daily_rates = [70.0, 72.0]
        trend = agent._calculate_overall_trend(daily_rates)

        assert trend == "stable"

    def test_calculate_period_trends(self, agent):
        """Test period trend calculation."""
        daily_rates = [50.0] * 35  # 35 days to ensure monthly trend

        weekly_trend, monthly_trend = agent._calculate_period_trends(daily_rates)

        assert len(weekly_trend) == 5  # 5 weeks
        assert all(
            rate == pytest.approx(50.0, abs=0.01) for rate in weekly_trend
        )
        assert len(monthly_trend) == 1  # 1 month approximation

    def test_calculate_consistency_score_high(self, agent):
        """Test consistency score calculation for high consistency."""
        daily_rates = [70.0] * 30  # Very consistent
        score = agent._calculate_consistency_score(daily_rates)

        assert score > 90  # Should be very high

    def test_calculate_consistency_score_low(self, agent):
        """Test consistency score calculation for low consistency."""
        daily_rates = [20.0, 80.0] * 15  # Very inconsistent
        score = agent._calculate_consistency_score(daily_rates)

        assert score < 80  # Should be lower due to inconsistency

    def test_calculate_consistency_score_empty(self, agent):
        """Test consistency score calculation with no data."""
        score = agent._calculate_consistency_score([])

        assert score == pytest.approx(0.0, abs=0.01)

    def test_generate_trend_recommendations_improving(self, agent):
        """Test trend recommendations for improving trend."""
        recommendations = agent._generate_trend_recommendations(
            "improving", 80.0, ["Monday"]
        )

        assert len(recommendations) >= 1
        assert any("Monday" in rec for rec in recommendations)

    def test_generate_trend_recommendations_declining(self, agent):
        """Test trend recommendations for declining trend."""
        recommendations = agent._generate_trend_recommendations(
            "declining", 60.0, ["Tuesday"]
        )

        assert len(recommendations) >= 1
        assert any("strategy" in rec.lower() for rec in recommendations)

    def test_generate_trend_recommendations_low_consistency(self, agent):
        """Test trend recommendations for low consistency."""
        recommendations = agent._generate_trend_recommendations(
            "stable", 40.0, ["Wednesday"]
        )

        assert len(recommendations) >= 1
        assert any("consistent" in rec.lower() or "routines" in rec.lower()
                  for rec in recommendations)

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_calculate_streak(self, mock_session_factory, agent, sample_user_id):
        """Test streak calculation."""
        # Mock daily plans with a 5-day streak
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock the query results
        mock_plans = []
        now = datetime.now(timezone.utc)
        for i in range(5):
            plan_date = (now - timedelta(days=i)).date()
            mock_plan = Mock()
            mock_plan.plan_date = plan_date
            mock_plan.tasks = ["task1", "task2"]
            mock_plan.completed_tasks = ["task1", "task2"]  # 100% completion
            mock_plans.append(mock_plan)

        mock_result = Mock()
        mock_scalars = Mock()
        mock_scalars.all.return_value = mock_plans
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        async with agent:
            streak = await agent._calculate_streak(sample_user_id)

        assert streak == 5

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_calculate_streak_broken(self, mock_session_factory, agent, sample_user_id):
        """Test streak calculation with broken streak."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock plans: 3 days streak, then broken
        mock_plans = []
        now = datetime.now(timezone.utc)
        for i in range(5):
            plan_date = (now - timedelta(days=i)).date()
            mock_plan = Mock()
            mock_plan.plan_date = plan_date
            if i < 3:  # First 3 days completed
                mock_plan.tasks = ["task1", "task2"]
                mock_plan.completed_tasks = ["task1", "task2"]
            else:  # Last 2 days incomplete
                mock_plan.tasks = ["task1", "task2"]
                mock_plan.completed_tasks = ["task1"]  # Only 50% complete
            mock_plans.append(mock_plan)

        mock_result = Mock()
        mock_scalars = Mock()
        mock_scalars.all.return_value = mock_plans
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        async with agent:
            streak = await agent._calculate_streak(sample_user_id)

        assert streak == 3

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_calculate_period_completion_rate(self, mock_session_factory, agent, sample_user_id):
        """Test period completion rate calculation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock daily plans
        mock_plans = []
        for _ in range(7):  # 7 days
            mock_plan = Mock()
            mock_plan.tasks = ["task1", "task2", "task3"]
            mock_plan.completed_tasks = ["task1", "task2"]  # 2/3 complete
            mock_plans.append(mock_plan)

        mock_result = Mock()
        mock_scalars = Mock()
        mock_scalars.all.return_value = mock_plans
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        async with agent:
            rate = await agent._calculate_period_completion_rate(sample_user_id, 7)

        expected_rate = (2/3) * 100  # 66.67%
        assert rate == pytest.approx(expected_rate, abs=0.01)

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_calculate_period_completion_rate_no_tasks(self, mock_session_factory, agent, sample_user_id):
        """Test period completion rate with no tasks."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock empty plans
        mock_result = Mock()
        mock_scalars = Mock()
        mock_scalars.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        async with agent:
            rate = await agent._calculate_period_completion_rate(sample_user_id, 7)

        assert rate == pytest.approx(0.0, abs=0.01)

    @patch('life_coach.database.database.async_session_factory')
    @pytest.mark.asyncio
    async def test_generate_progress_report(self, mock_session_factory, agent, sample_user_id, sample_goals):
        """Test comprehensive progress report generation."""
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_session.close = AsyncMock()

        # Mock all the required methods
        with patch.object(agent, 'get_progress_metrics') as mock_metrics, \
             patch.object(agent, 'get_goal_progress') as mock_progress, \
             patch.object(agent, 'get_trend_analysis') as mock_trends:

            mock_metrics.return_value = ProgressMetrics(
                total_goals=3, active_goals=2, completed_goals=1
            )
            mock_progress.return_value = [
                GoalProgress(
                    goal_id="goal_1", title="Test Goal", category="health",
                    status="active", created_at=datetime.now(timezone.utc),
                    target_date=datetime.now(timezone.utc) + timedelta(days=30),
                    days_remaining=25, completion_percentage=75.0, tasks_completed=15,
                    total_tasks=20, last_activity=datetime.now(timezone.utc) - timedelta(hours=2),
                    streak_days=5,
                    weekly_progress=[], blockers=[], achievements=[]
                )
            ]
            mock_trends.return_value = TrendAnalysis(
                overall_trend="improving", weekly_trend=[60.0, 70.0],
                monthly_trend=[65.0], peak_performance_days=["Monday"],
                low_performance_days=["Friday"], consistency_score=75.0,
                recommendations=["Keep it up!"]
            )

            async with agent:
                report = await agent.generate_progress_report(sample_user_id)

            assert "metrics" in report
            assert "goal_progress" in report
            assert "trends" in report
            assert "generated_at" in report
            assert report["report_type"] == "comprehensive_progress"


class TestProgressTrackerIntegration:
    """Integration tests for progress tracking functionality."""

    @pytest.mark.asyncio
    async def test_agent_context_management(self):
        """Test proper context management for database sessions."""
        agent = AccountabilityAgent()

        # Test that agent can be used as async context manager
        async with agent:
            assert agent.session is not None

        # After exiting context, session should be closed
        assert agent.session is None

    def test_progress_data_structures(self):
        """Test that progress data structures work together."""
        # Create sample data
        metrics = ProgressMetrics(
            total_goals=5, active_goals=3, completed_goals=2,
            completion_rate=40.0, streak_days=10
        )

        progress = GoalProgress(
            goal_id="goal_1", title="Test", category="health",
            status="active", created_at=datetime.now(timezone.utc),
            target_date=datetime.now(timezone.utc) + timedelta(days=30),
            days_remaining=25, completion_percentage=75.0, tasks_completed=15,
            total_tasks=20, last_activity=datetime.now(timezone.utc) - timedelta(hours=2),
            streak_days=8,
            weekly_progress=[], blockers=[], achievements=[]
        )

        analysis = TrendAnalysis(
            overall_trend="improving", weekly_trend=[60.0, 70.0],
            monthly_trend=[65.0], peak_performance_days=["Mon"],
            low_performance_days=["Fri"], consistency_score=75.0,
            recommendations=["Good job!"]
        )

        # Test serialization
        metrics_dict = asdict(metrics)
        progress_dict = asdict(progress)
        analysis_dict = asdict(analysis)

        assert metrics_dict["total_goals"] == 5
        assert progress_dict["completion_percentage"] == pytest.approx(
            75.0, abs=0.01
        )
        assert analysis_dict["overall_trend"] == "improving"

    def test_error_handling_no_session(self):
        """Test error handling when session is not available."""
        agent = AccountabilityAgent()

        # Methods should handle gracefully when session is None
        # (though in practice they would be called within context manager)
        assert agent.session is None
