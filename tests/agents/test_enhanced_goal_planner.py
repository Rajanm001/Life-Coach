"""Tests for the enhanced goal planner agent."""
import pytest
import os
from datetime import datetime, timedelta
from dataclasses import asdict

from life_coach.agents.enhanced_goal_planner import (
    EnhancedGoalPlanningAgent,
    GoalCategory,
    GoalPriority,
    SMARTGoal,
    GoalMilestone,
    GoalPlan
)


class TestEnhancedGoalPlanningAgent:
    """Test cases for the enhanced goal planning agent."""

    @pytest.fixture
    def agent(self):
        """Create a test instance of the enhanced goal planner with real LLM."""
        # Use real LLM for testing - ensure OPENAI_API_KEY is set
        import os
        if not os.getenv('OPENAI_API_KEY'):
            pytest.skip("OPENAI_API_KEY environment variable not set - skipping LLM tests")

        agent = EnhancedGoalPlanningAgent()
        return agent

    @pytest.fixture
    def sample_user_goal(self):
        """Sample user goal for testing."""
        return "I want to lose 10 pounds in 3 months by exercising regularly"

    @pytest.fixture
    def sample_user_context(self):
        """Sample user context for testing."""
        return {
            "fitness_level": "beginner",
            "available_time": "1 hour per day",
            "previous_attempts": ["tried gym membership last year"],
            "motivation_level": 7,
            "lifestyle": "sedentary office job"
        }

    @pytest.fixture
    def sample_analysis_result(self):
        """Sample analysis result from goal analysis."""
        return {
            "category": "health",
            "priority": "high",
            "timeframe": "3 months",
            "complexity": "moderate",
            "skills_required": ["exercise knowledge", "nutrition basics"],
            "resources_required": ["gym membership", "fitness tracker"],
            "motivation_level": 7,
            "previous_attempts": ["gym membership"],
            "constraints": ["limited time", "beginner level"]
        }

    def test_goal_categories_enum(self):
        """Test GoalCategory enum values."""
        assert GoalCategory.HEALTH.value == "health"
        assert GoalCategory.CAREER.value == "career"
        assert GoalCategory.EDUCATION.value == "education"
        assert GoalCategory.FINANCE.value == "finance"
        assert GoalCategory.RELATIONSHIPS.value == "relationships"
        assert GoalCategory.PERSONAL.value == "personal"
        assert GoalCategory.SPIRITUAL.value == "spiritual"
        assert GoalCategory.HOBBY.value == "hobby"

    def test_goal_priority_enum(self):
        """Test GoalPriority enum values."""
        assert GoalPriority.LOW.value == "low"
        assert GoalPriority.MEDIUM.value == "medium"
        assert GoalPriority.HIGH.value == "high"
        assert GoalPriority.CRITICAL.value == "critical"

    def test_smart_goal_dataclass(self):
        """Test SMARTGoal dataclass."""
        goal = SMARTGoal(
            specific="Exercise for 30 minutes daily",
            measurable="Track workouts in fitness app",
            achievable="Start with beginner routine",
            relevant="Improve health and fitness",
            time_bound="Complete within 3 months",
            original_goal="Get fit"
        )

        assert goal.specific == "Exercise for 30 minutes daily"
        assert goal.original_goal == "Get fit"

    def test_goal_milestone_dataclass(self):
        """Test GoalMilestone dataclass."""
        milestone = GoalMilestone(
            title="Week 1: Establish routine",
            description="Set up daily exercise schedule",
            target_date=datetime.now() + timedelta(days=7),
            success_criteria=["Complete 5 workouts", "Track progress"],
            resources_needed=["Fitness app", "Workout clothes"],
            estimated_effort="low"
        )

        assert milestone.title == "Week 1: Establish routine"
        assert milestone.estimated_effort == "low"
        assert len(milestone.success_criteria) == 2

    def test_goal_plan_dataclass(self):
        """Test GoalPlan dataclass."""
        smart_goal = SMARTGoal(
            specific="Exercise daily",
            measurable="Track workouts",
            achievable="Start slow",
            relevant="Health improvement",
            time_bound="3 months",
            original_goal="Get fit"
        )

        milestone = GoalMilestone(
            title="Start exercising",
            description="Begin workout routine",
            target_date=datetime.now() + timedelta(days=7),
            success_criteria=["Complete workout"],
            resources_needed=["Gym access"],
            estimated_effort="medium"
        )

        plan = GoalPlan(
            goal=smart_goal,
            category=GoalCategory.HEALTH,
            priority=GoalPriority.HIGH,
            milestones=[milestone],
            total_timeline=timedelta(days=90),
            success_probability=0.75,
            motivation_factors=["Health benefits", "Energy boost"],
            potential_obstacles=["Time constraints", "Motivation dips"],
            accountability_measures=["Weekly check-ins", "Progress tracking"]
        )

        assert plan.category == GoalCategory.HEALTH
        assert plan.success_probability == pytest.approx(0.75, abs=0.01)
        assert len(plan.milestones) == 1
        assert len(plan.motivation_factors) == 2

    @pytest.mark.asyncio
    async def test_analyze_goal_request(self, agent, sample_user_goal, sample_user_context):
        """Test goal request analysis with real LLM."""
        result = await agent.analyze_goal_request(sample_user_goal, sample_user_context)

        assert isinstance(result, dict)
        assert "category" in result
        assert "priority" in result
        # Verify the result contains expected structure
        assert result["category"] in ["health", "career", "education", "finance", "relationships", "personal", "spiritual", "hobby"]
        assert result["priority"] in ["low", "medium", "high", "critical"]

    @pytest.mark.asyncio
    async def test_generate_smart_goal(self, agent, sample_user_goal, sample_analysis_result):
        """Test SMART goal generation with real LLM."""
        smart_goal = await agent.generate_smart_goal(sample_user_goal, sample_analysis_result)

        assert isinstance(smart_goal, SMARTGoal)
        assert smart_goal.original_goal == sample_user_goal
        # Verify SMART components are present
        assert len(smart_goal.specific) > 0
        assert len(smart_goal.measurable) > 0
        assert len(smart_goal.achievable) > 0
        assert len(smart_goal.relevant) > 0
        assert len(smart_goal.time_bound) > 0

    @pytest.mark.asyncio
    async def test_create_milestones(self, agent, sample_analysis_result):
        """Test milestone creation with real LLM."""
        smart_goal = SMARTGoal(
            specific="Lose 10 pounds",
            measurable="Track weight",
            achievable="Exercise regularly",
            relevant="Health improvement",
            time_bound="3 months",
            original_goal="Weight loss goal"
        )

        milestones = await agent.create_milestones(smart_goal, sample_analysis_result)

        assert len(milestones) >= 2  # Should have at least 2 milestones
        assert isinstance(milestones[0], GoalMilestone)
        assert milestones[0].title is not None
        assert milestones[1].estimated_effort is not None

    @pytest.mark.asyncio
    async def test_calculate_success_probability(self, agent):
        """Test success probability calculation with real LLM."""
        goal_plan = GoalPlan(
            goal=SMARTGoal(
                specific="Test goal",
                measurable="Test measure",
                achievable="Test achievable",
                relevant="Test relevant",
                time_bound="Test time",
                original_goal="Test"
            ),
            category=GoalCategory.HEALTH,
            priority=GoalPriority.HIGH,
            milestones=[],
            total_timeline=timedelta(days=90),
            success_probability=0.0,
            motivation_factors=[],
            potential_obstacles=[],
            accountability_measures=[]
        )

        user_history = {"previous_success_rate": 0.8}

        probability = await agent.calculate_success_probability(
            goal_plan, user_history
        )

        # The method should return a float between 0 and 1
        assert isinstance(probability, float)
        assert 0.0 <= probability <= 1.0

    @pytest.mark.asyncio
    async def test_generate_motivation_strategy(self, agent):
        """Test motivation strategy generation with real LLM."""
        goal_plan = GoalPlan(
            goal=SMARTGoal(
                specific="Test goal",
                measurable="Test",
                achievable="Test",
                relevant="Test",
                time_bound="Test",
                original_goal="Test"
            ),
            category=GoalCategory.HEALTH,
            priority=GoalPriority.HIGH,
            milestones=[],
            total_timeline=timedelta(days=90),
            success_probability=0.0,
            motivation_factors=[],
            potential_obstacles=[],
            accountability_measures=[]
        )

        motivation, obstacles, measures = await agent.generate_motivation_strategy(
            goal_plan
        )

        assert len(motivation) >= 3  # At least 3 motivation factors
        assert len(obstacles) >= 3   # Should have at least 3 obstacles
        assert len(measures) >= 3    # Should have at least 3 measures
        assert any("health" in factor.lower() for factor in motivation)

    def test_parse_relative_date_weeks(self, agent):
        """Test parsing relative dates in weeks."""
        now = datetime.now()
        result = agent._parse_relative_date("2 weeks")

        expected = now + timedelta(weeks=2)
        assert abs((result - expected).days) <= 1  # Allow for small time diff

    def test_parse_relative_date_months(self, agent):
        """Test parsing relative dates in months."""
        now = datetime.now()
        result = agent._parse_relative_date("3 months")

        expected = now + timedelta(days=90)  # Approximate
        assert abs((result - expected).days) <= 5  # Allow for approximation

    def test_parse_relative_date_invalid(self, agent):
        """Test parsing invalid relative dates."""
        now = datetime.now()
        result = agent._parse_relative_date("invalid")

        expected = now + timedelta(weeks=1)  # Default fallback
        assert abs((result - expected).days) <= 1

    def test_calculate_total_timeline_with_milestones(self, agent):
        """Test total timeline calculation with milestones."""
        now = datetime.now()
        milestones = [
            GoalMilestone(
                title="Milestone 1",
                description="First milestone",
                target_date=now + timedelta(days=30),
                success_criteria=[],
                resources_needed=[],
                estimated_effort="medium"
            ),
            GoalMilestone(
                title="Milestone 2",
                description="Second milestone",
                target_date=now + timedelta(days=60),
                success_criteria=[],
                resources_needed=[],
                estimated_effort="high"
            )
        ]

        timeline = agent._calculate_total_timeline(milestones)

        assert timeline.days >= 59  # Should be close to 60 days
        assert timeline.days <= 61  # Allow for small datetime precision issues

    def test_calculate_total_timeline_empty(self, agent):
        """Test total timeline calculation with no milestones."""
        timeline = agent._calculate_total_timeline([])

        assert timeline.days == 7  # Default to 1 week

    @pytest.mark.asyncio
    async def test_create_comprehensive_goal_plan(self, agent,
                                                  sample_user_goal, sample_user_context):
        """Test comprehensive goal plan creation with real LLM."""
        user_history = {"success_rate": 0.7}

        plan = await agent.create_comprehensive_goal_plan(
            sample_user_goal, sample_user_context, user_history
        )

        assert isinstance(plan, GoalPlan)
        assert plan.category == GoalCategory.HEALTH
        assert plan.priority == GoalPriority.HIGH
        # Success probability should be a float between 0 and 1
        assert isinstance(plan.success_probability, float)
        assert 0.0 <= plan.success_probability <= 1.0
        assert len(plan.milestones) >= 1
        assert len(plan.motivation_factors) >= 1

    @pytest.mark.asyncio
    async def test_optimize_goal_plan(self, agent):
        """Test goal plan optimization with real LLM."""
        goal_plan = GoalPlan(
            goal=SMARTGoal(
                specific="Test goal",
                measurable="Test",
                achievable="Test",
                relevant="Test",
                time_bound="Test",
                original_goal="Test"
            ),
            category=GoalCategory.HEALTH,
            priority=GoalPriority.HIGH,
            milestones=[],
            total_timeline=timedelta(days=90),
            success_probability=0.5,
            motivation_factors=[],
            potential_obstacles=[],
            accountability_measures=[]
        )

        user_feedback = {"too_ambitious": True, "needs_more_time": True}

        optimized_plan = await agent.optimize_goal_plan(goal_plan,
                                                        user_feedback)

        assert isinstance(optimized_plan, GoalPlan)
        # In the current implementation, it just returns the same plan
        assert optimized_plan.success_probability == pytest.approx(
            0.5, abs=0.01
        )


class TestGoalPlanningIntegration:
    """Integration tests for goal planning functionality."""

    @pytest.mark.asyncio
    async def test_end_to_end_goal_planning(self):
        """Test complete goal planning workflow."""
        agent = EnhancedGoalPlanningAgent()

        # This would normally call all the methods in sequence
        # For testing, we verify the agent can be instantiated
        assert agent is not None

    def test_goal_plan_serialization(self):
        """Test that goal plans can be serialized."""
        smart_goal = SMARTGoal(
            specific="Read daily",
            measurable="Track pages",
            achievable="30 minutes/day",
            relevant="Knowledge growth",
            time_bound="1 year",
            original_goal="Read 12 books"
        )

        plan = GoalPlan(
            goal=smart_goal,
            category=GoalCategory.EDUCATION,
            priority=GoalPriority.MEDIUM,
            milestones=[],
            total_timeline=timedelta(days=365),
            success_probability=0.7,
            motivation_factors=["Learning", "Growth"],
            potential_obstacles=["Time", "Distractions"],
            accountability_measures=["Monthly reviews"]
        )

        # Test serialization
        plan_dict = asdict(plan)
        assert plan_dict["success_probability"] == pytest.approx(0.7, abs=0.01)
        # Enum should be serialized as the enum object
        assert plan_dict["category"] == GoalCategory.EDUCATION
        assert len(plan_dict["motivation_factors"]) == 2

    def test_goal_category_from_string(self):
        """Test creating GoalCategory from string."""
        category = GoalCategory("health")
        assert category == GoalCategory.HEALTH

        with pytest.raises(ValueError):
            GoalCategory("invalid_category")

    def test_goal_priority_from_string(self):
        """Test creating GoalPriority from string."""
        priority = GoalPriority("high")
        assert priority == GoalPriority.HIGH

        with pytest.raises(ValueError):
            GoalPriority("invalid_priority")
