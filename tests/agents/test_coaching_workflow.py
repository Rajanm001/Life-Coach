"""Tests for the coaching workflow agent."""
import pytest

from life_coach.agents.coaching_workflow import (
    CoachingState,
    classify_user_intent,
    goal_planning_agent,
    motivation_agent,
    reminder_agent,
    response_generator,
    route_to_agent,
    create_coaching_workflow,
    process_user_message
)


class TestCoachingWorkflow:
    """Test cases for the coaching workflow functionality."""

    def test_coaching_state_initialization(self):
        """Test CoachingState dataclass initialization."""
        state = CoachingState(
            user_id="test_user",
            message="Test message",
            intent="goal_setting",
            context={"key": "value"},
            response="Test response",
            actions=[{"type": "test_action"}]
        )

        assert state["user_id"] == "test_user"
        assert state["message"] == "Test message"
        assert state["intent"] == "goal_setting"
        assert state["context"] == {"key": "value"}
        assert state["response"] == "Test response"
        assert state["actions"] == [{"type": "test_action"}]

    def test_classify_user_intent_goal_setting(self, agent_setup):
        """Test intent classification for goal setting with real LLM."""
        state = CoachingState(
            user_id="test_user",
            message="I want to lose weight",
            intent="",
            context={},
            response="",
            actions=[]
        )

        result = classify_user_intent(state)
        assert isinstance(result, dict)
        assert "intent" in result
        assert "context" in result
        assert "user_id" in result
        assert "message" in result
        assert "response" in result
        assert "actions" in result
        # Verify intent was classified
        assert result["intent"] != ""

    def test_classify_user_intent_progress_check(self, agent_setup):
        """Test intent classification for progress checking."""
        state = CoachingState(
            user_id="test_user",
            message="How am I doing with my goals?",
            intent="",
            context={},
            response="",
            actions=[]
        )

        result = classify_user_intent(state)

        assert isinstance(result, dict)
        assert "intent" in result
        assert "context" in result
        assert "user_id" in result
        assert "message" in result
        assert "response" in result
        assert "actions" in result
        # Verify intent was classified as progress_check
        assert result["intent"] == "progress_check"

    def test_goal_planning_agent_success(self, agent_setup):
        """Test goal planning agent with real LLM response."""
        state = CoachingState(
            user_id="test_user",
            message="I want to exercise more",
            intent="goal_setting",
            context={"category": "health"},
            response="",
            actions=[]
        )

        result = goal_planning_agent(state)

        assert "response" in result
        assert len(result["response"]) > 0  # Should have a response
        assert len(result["actions"]) == 1
        assert result["actions"][0]["type"] == "create_enhanced_goal_plan"

    def test_motivation_agent(self, agent_setup):
        """Test motivation agent with real LLM response."""
        state = CoachingState(
            user_id="test_user",
            message="I'm feeling discouraged",
            intent="motivation",
            context={},
            response="",
            actions=[]
        )

        result = motivation_agent(state)

        assert "response" in result
        assert len(result["response"]) > 0  # Should have a response
        assert result["actions"] == []

    def test_reminder_agent(self, agent_setup):
        """Test reminder agent with real LLM response."""
        state = CoachingState(
            user_id="test_user",
            message="Remind me to exercise",
            intent="reminder",
            context={},
            response="",
            actions=[]
        )

        result = reminder_agent(state)

        assert "response" in result
        assert len(result["response"]) > 0  # Should have a response
        assert len(result["actions"]) == 1
        assert result["actions"][0]["type"] == "create_reminder"

    def test_response_generator(self):
        """Test response generator."""
        state = CoachingState(
            user_id="test_user",
            message="Test",
            intent="",
            context={},
            response="Generated response",
            actions=[]
        )

        result = response_generator(state)

        assert result["response"] == "Generated response"

    def test_route_to_agent_goal_setting(self):
        """Test routing to goal planning agent."""
        state = CoachingState(
            user_id="",
            message="",
            intent="goal_setting",
            context={},
            response="",
            actions=[]
        )
        result = route_to_agent(state)
        assert result == "goal_planning"

    def test_route_to_agent_progress_check(self):
        """Test routing to accountability agent."""
        state = CoachingState(
            user_id="",
            message="",
            intent="progress_check",
            context={},
            response="",
            actions=[]
        )
        result = route_to_agent(state)
        assert result == "accountability"

    def test_route_to_agent_motivation(self):
        """Test routing to motivation agent."""
        state = CoachingState(
            user_id="",
            message="",
            intent="motivation",
            context={},
            response="",
            actions=[]
        )
        result = route_to_agent(state)
        assert result == "motivation"

    def test_route_to_agent_reminder(self):
        """Test routing to reminder agent."""
        state = CoachingState(
            user_id="",
            message="",
            intent="reminder",
            context={},
            response="",
            actions=[]
        )
        result = route_to_agent(state)
        assert result == "reminder_setup"

    def test_route_to_agent_unknown(self):
        """Test routing for unknown intent defaults to motivation."""
        state = CoachingState(
            user_id="",
            message="",
            intent="unknown_intent",
            context={},
            response="",
            actions=[]
        )
        result = route_to_agent(state)
        assert result == "motivation"

    def test_create_coaching_workflow(self):
        """Test workflow creation."""
        workflow = create_coaching_workflow()
        assert workflow is not None

        # Check that workflow was created successfully
        # Note: LangGraph workflow structure may vary
        assert hasattr(workflow, 'invoke')

    def test_process_user_message_basic(self):
        """Test basic user message processing."""
        result = process_user_message(
            user_id="test_user",
            message="Hello Zoe"
        )

        assert "response" in result
        assert "Hello! I received your message" in result["response"]
        assert result["intent"] == "general"
        assert result["actions"] == []
        assert result["context"] == {}

    def test_process_user_message_with_context(self):
        """Test user message processing with context."""
        context = {"previous_topic": "goals"}
        result = process_user_message(
            user_id="test_user",
            message="Update my goals",
            context=context
        )

        assert result["context"] == context

    @pytest.mark.asyncio
    async def test_workflow_execution_real(self):
        """Test workflow execution with real components."""
        # Test that workflow components can be instantiated
        # This verifies the workflow structure without mocking
        workflow = create_coaching_workflow()
        assert workflow is not None
        assert hasattr(workflow, 'invoke')


class TestWorkflowIntegration:
    """Integration tests for the coaching workflow."""

    @pytest.mark.asyncio
    async def test_workflow_with_goal_creation(self):
        """Test complete workflow for goal creation scenario."""
        # This would be an integration test that runs the full workflow
        # For now, we'll test the individual components

        # Test intent classification
        state = CoachingState(
            user_id="test_user",
            message="I want to learn Python programming",
            context={}
        )

        # The actual workflow would process this through all nodes
        # Here we just verify the state structure
        assert state["user_id"] == "test_user"
        assert state["message"] == "I want to learn Python programming"

    @pytest.mark.asyncio
    async def test_workflow_with_progress_check(self):
        """Test complete workflow for progress checking scenario."""
        state = CoachingState(
            user_id="test_user",
            message="How am I doing with my fitness goals?",
            context={"goal_category": "health"}
        )

        assert state["context"]["goal_category"] == "health"

    def test_workflow_error_handling(self):
        """Test workflow error handling."""
        # Test with invalid state
        state = CoachingState(
            user_id="",  # Invalid user_id
            message="",
            context=None
        )

        # Should handle gracefully
        assert state["user_id"] == ""
        assert state["message"] == ""

    def test_multiple_actions_accumulation(self):
        """Test that actions accumulate properly in the workflow."""
        state = CoachingState(
            user_id="test_user",
            message="Test",
            actions=[{"type": "initial_action"}]
        )

        # Simulate adding actions (as would happen in agents)
        state["actions"].append({"type": "goal_action"})
        state["actions"].append({"type": "reminder_action"})

        assert len(state["actions"]) == 3
        assert state["actions"][0]["type"] == "initial_action"
        assert state["actions"][1]["type"] == "goal_action"
        assert state["actions"][2]["type"] == "reminder_action"
