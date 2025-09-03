"""Enhanced goal planning agent with advanced algorithms."""
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import re

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser

from ..config.settings import settings


class GoalCategory(Enum):
    """Goal categories for better organization."""
    HEALTH = "health"
    CAREER = "career"
    EDUCATION = "education"
    FINANCE = "finance"
    RELATIONSHIPS = "relationships"
    PERSONAL = "personal"
    SPIRITUAL = "spiritual"
    HOBBY = "hobby"


class GoalPriority(Enum):
    """Goal priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SMARTGoal:
    """SMART goal structure."""
    specific: str
    measurable: str
    achievable: str
    relevant: str
    time_bound: str
    original_goal: str


@dataclass
class GoalMilestone:
    """Goal milestone structure."""
    title: str
    description: str
    target_date: datetime
    success_criteria: List[str]
    resources_needed: List[str]
    estimated_effort: str  # "low", "medium", "high"


@dataclass
class GoalPlan:
    """Complete goal plan with milestones and tracking."""
    goal: SMARTGoal
    category: GoalCategory
    priority: GoalPriority
    milestones: List[GoalMilestone]
    total_timeline: timedelta
    success_probability: float
    motivation_factors: List[str]
    potential_obstacles: List[str]
    accountability_measures: List[str]


class EnhancedGoalPlanningAgent:
    """Enhanced goal planning agent with advanced algorithms."""

    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0.7,
            api_key=settings.openai_api_key
        )

    async def analyze_goal_request(
        self, user_goal: str, user_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze user's goal request and extract key information."""
        prompt = ChatPromptTemplate.from_template("""
        Analyze the user's goal request and extract key information
        for goal planning.

        User Goal: {goal}
        User Context: {context}

        Return a JSON with:
        - category: One of [health, career, education, finance,
          relationships, personal, spiritual, hobby]
        - priority: One of [low, medium, high, critical] based on
          urgency and importance
        - timeframe: Suggested timeline in days/weeks/months
        - complexity: One of [simple, moderate, complex, challenging]
        - skills_required: List of skills needed
        - resources_required: List of resources needed
        - motivation_level: User's current motivation (1-10)
        - previous_attempts: Any mention of past attempts
        - constraints: Time, financial, or other constraints mentioned
        """)

        chain = prompt | self.llm | JsonOutputParser()
        analysis = await chain.ainvoke({
            "goal": user_goal,
            "context": user_context
        })

        return analysis

    async def generate_smart_goal(self, user_goal: str, analysis: Dict[str, Any]) -> SMARTGoal:
        """Convert user's goal into SMART format."""
        prompt = ChatPromptTemplate.from_template("""
        Convert this goal into SMART format (Specific, Measurable, Achievable, Relevant, Time-bound).

        Original Goal: {goal}
        Analysis: {analysis}

        Return a JSON with:
        - specific: Make the goal specific and clear
        - measurable: How will success be measured?
        - achievable: Is this realistically achievable?
        - relevant: Why is this goal important?
        - time_bound: When should this be completed?
        - original_goal: The original goal text
        """)

        chain = prompt | self.llm | JsonOutputParser()
        smart_data = await chain.ainvoke({
            "goal": user_goal,
            "analysis": analysis
        })

        return SMARTGoal(**smart_data)

    async def create_milestones(self, smart_goal: SMARTGoal, analysis: Dict[str, Any]) -> List[GoalMilestone]:
        """Create detailed milestones for the goal."""
        prompt = ChatPromptTemplate.from_template("""
        Break down this SMART goal into actionable milestones.

        SMART Goal:
        - Specific: {specific}
        - Measurable: {measurable}
        - Achievable: {achievable}
        - Relevant: {relevant}
        - Time-bound: {time_bound}

        Analysis: {analysis}

        Create 3-7 milestones. For each milestone return:
        - title: Clear milestone title
        - description: Detailed description of what needs to be done
        - target_date: When this milestone should be completed (relative to goal start)
        - success_criteria: List of 2-3 criteria to consider this milestone complete
        - resources_needed: List of resources/tools needed for this milestone
        - estimated_effort: One of [low, medium, high]

        Return as JSON array of milestone objects.
        """)

        chain = prompt | self.llm | JsonOutputParser()
        milestones_data = await chain.ainvoke({
            "specific": smart_goal.specific,
            "measurable": smart_goal.measurable,
            "achievable": smart_goal.achievable,
            "relevant": smart_goal.relevant,
            "time_bound": smart_goal.time_bound,
            "analysis": analysis
        })

        milestones = []
        for item in milestones_data:
            # Parse target_date (assuming it's in format like "2 weeks", "1 month", etc.)
            target_date = self._parse_relative_date(item["target_date"])

            milestone = GoalMilestone(
                title=item["title"],
                description=item["description"],
                target_date=target_date,
                success_criteria=item["success_criteria"],
                resources_needed=item["resources_needed"],
                estimated_effort=item["estimated_effort"]
            )
            milestones.append(milestone)

        return milestones

    async def calculate_success_probability(self, goal_plan: GoalPlan, user_history: Dict[str, Any]) -> float:
        """Calculate success probability based on various factors."""
        prompt = ChatPromptTemplate.from_template("""
        Calculate the success probability for this goal plan and return
        ONLY a JSON object.

        Goal Plan:
        - Category: {category}
        - Priority: {priority}
        - Complexity: {complexity}
        - Timeline: {timeline_days} days
        - Number of milestones: {milestone_count}
        - User's motivation level: {motivation}/10

        User History: {history}

        Consider factors like:
        - Goal complexity vs timeline
        - User's past success rate
        - Motivation level
        - Resource availability
        - Milestone breakdown quality

        Return ONLY a JSON object with this exact format:
        {{"probability": 0.75, "reasoning": "brief explanation"}}

        Do not include any text before or after the JSON.
        """)

        chain = prompt | self.llm | JsonOutputParser()
        result = await chain.ainvoke({
            "category": goal_plan.category.value,
            "priority": goal_plan.priority.value,
            "complexity": "complex",  # This should come from analysis
            "timeline_days": goal_plan.total_timeline.days,
            "milestone_count": len(goal_plan.milestones),
            "motivation": 7,  # This should come from analysis
            "history": user_history
        })

        return result.get("probability", 0.5)

    async def generate_motivation_strategy(
        self, goal_plan: GoalPlan
    ) -> Tuple[List[str], List[str], List[str]]:
        """Generate motivation factors, obstacles, and accountability
        measures."""
        prompt = ChatPromptTemplate.from_template("""
        Create a comprehensive motivation and accountability strategy
        for this goal.

        Goal: {goal_title}
        Category: {category}
        Timeline: {timeline_days} days

        Return a JSON with:
        - motivation_factors: List of 3-5 motivational elements
        - potential_obstacles: List of 3-5 potential challenges
        - accountability_measures: List of 3-5 accountability strategies
        """)

        chain = prompt | self.llm | JsonOutputParser()
        strategy = await chain.ainvoke({
            "goal_title": goal_plan.goal.specific,
            "category": goal_plan.category.value,
            "timeline_days": goal_plan.total_timeline.days
        })

        return (
            strategy.get("motivation_factors", []),
            strategy.get("potential_obstacles", []),
            strategy.get("accountability_measures", [])
        )

    async def create_comprehensive_goal_plan(
        self,
        user_goal: str,
        user_context: Dict[str, Any],
        user_history: Dict[str, Any] = None
    ) -> GoalPlan:
        """Create a comprehensive goal plan with all advanced features."""

        # Step 1: Analyze the goal request
        analysis = await self.analyze_goal_request(user_goal, user_context)

        # Step 2: Convert to SMART goal
        smart_goal = await self.generate_smart_goal(user_goal, analysis)

        # Step 3: Create milestones
        milestones = await self.create_milestones(smart_goal, analysis)

        # Step 4: Determine category and priority
        category = GoalCategory(analysis.get("category", "personal"))
        priority = GoalPriority(analysis.get("priority", "medium"))

        # Step 5: Calculate timeline
        total_timeline = self._calculate_total_timeline(milestones)

        # Step 6: Create initial goal plan
        goal_plan = GoalPlan(
            goal=smart_goal,
            category=category,
            priority=priority,
            milestones=milestones,
            total_timeline=total_timeline,
            success_probability=0.0,  # Will be calculated next
            motivation_factors=[],
            potential_obstacles=[],
            accountability_measures=[]
        )

        # Step 7: Calculate success probability
        goal_plan.success_probability = await self.calculate_success_probability(
            goal_plan, user_history or {}
        )

        # Step 8: Generate motivation strategy
        (
            goal_plan.motivation_factors,
            goal_plan.potential_obstacles,
            goal_plan.accountability_measures
        ) = await self.generate_motivation_strategy(goal_plan)

        return goal_plan

    def _parse_relative_date(self, relative_date_str: str) -> datetime:
        """Parse relative date string into datetime object."""
        now = datetime.now()

        # Simple parsing for common formats
        match = re.search(r'\d+', relative_date_str)
        if not match:
            return now + timedelta(weeks=1)

        number = int(match.group())

        if "week" in relative_date_str.lower():
            return now + timedelta(weeks=number)
        elif "month" in relative_date_str.lower():
            # Approximate months as 30 days
            return now + timedelta(days=number * 30)
        elif "day" in relative_date_str.lower():
            return now + timedelta(days=number)
        else:
            # Default to 1 week if parsing fails
            return now + timedelta(weeks=1)

    def _calculate_total_timeline(
        self, milestones: List[GoalMilestone]
    ) -> timedelta:
        """Calculate total timeline from milestones."""
        if not milestones:
            return timedelta(weeks=1)

        # Find the latest milestone date
        latest_date = max(milestone.target_date for milestone in milestones)
        now = datetime.now()

        return latest_date - now if latest_date > now else timedelta(weeks=1)

    async def optimize_goal_plan(
        self, goal_plan: GoalPlan, user_feedback: Dict[str, Any]
    ) -> GoalPlan:
        """Optimize goal plan based on user feedback and progress."""
        prompt = ChatPromptTemplate.from_template("""
        Optimize this goal plan based on user feedback.

        Current Goal Plan:
        - Goal: {goal}
        - Success Probability: {probability}
        - Timeline: {timeline_days} days
        - Milestones: {milestone_count}

        User Feedback: {feedback}

        Suggest optimizations for:
        - Timeline adjustments
        - Milestone modifications
        - Resource additions
        - Motivation improvements
        - Obstacle mitigation

        Return optimization suggestions as JSON.
        """)

        chain = prompt | self.llm | JsonOutputParser()
        _ = await chain.ainvoke({
            "goal": goal_plan.goal.specific,
            "probability": goal_plan.success_probability,
            "timeline_days": goal_plan.total_timeline.days,
            "milestone_count": len(goal_plan.milestones),
            "feedback": user_feedback
        })

        # Apply optimizations (simplified version)
        # In a real implementation, this would modify the goal plan
        # based on suggestions
        return goal_plan


# Global instance
enhanced_goal_planner = EnhancedGoalPlanningAgent()
