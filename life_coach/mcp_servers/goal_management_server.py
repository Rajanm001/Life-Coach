"""Goal Management MCP Server for handling goals and planning."""
from typing import Any, Dict, List, Optional
import uuid
from datetime import datetime, timezone

from mcp.server import Server
import mcp.server

from ..database.database import get_db
from ..models.models import Goal, DailyPlan, User

# Constants
INVALID_USER_ID_ERROR = "Invalid user ID format"
USER_NOT_FOUND_ERROR = "User not found"
GOAL_NOT_FOUND_ERROR = "Goal not found"


class GoalManagementServer:
    """MCP Server for managing goals and planning."""

    def __init__(self):
        self.server = Server("goal-management")

    @mcp.server.tool()
    async def create_goal_plan(
        self,
        user_id: str,
        goals: List[Dict[str, Any]],
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate personalized goal plan."""
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            created_goals = []
            for goal_data in goals:
                goal = Goal(
                    user_id=user_uuid,
                    category=goal_data.get("category", "general"),
                    title=goal_data.get("title", ""),
                    description=goal_data.get("description"),
                    target_date=goal_data.get("target_date"),
                    status="active"
                )
                session.add(goal)
                created_goals.append(goal)

            await session.commit()

            # Refresh to get IDs
            for goal in created_goals:
                await session.refresh(goal)

            return {
                "success": True,
                "goals": [
                    {
                        "id": str(goal.id),
                        "category": goal.category,
                        "title": goal.title,
                        "description": goal.description,
                        "target_date": (
                            goal.target_date.isoformat()
                            if goal.target_date else None
                        ),
                        "status": goal.status
                    }
                    for goal in created_goals
                ]
            }

    @mcp.server.tool()
    async def get_user_goals(
        self,
        user_id: str,
        status: Optional[str] = None,
        category: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get user's goals with optional filtering."""
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            query = session.query(Goal).filter(Goal.user_id == user_uuid)

            if status:
                query = query.filter(Goal.status == status)
            if category:
                query = query.filter(Goal.category == category)

            result = await session.execute(query)
            goals = result.scalars().all()

            return {
                "goals": [
                    {
                        "id": str(goal.id),
                        "category": goal.category,
                        "title": goal.title,
                        "description": goal.description,
                        "target_date": (
                            goal.target_date.isoformat()
                            if goal.target_date else None
                        ),
                        "status": goal.status,
                        "created_at": goal.created_at.isoformat()
                    }
                    for goal in goals
                ]
            }

    @mcp.server.tool()
    async def update_goal(
        self,
        goal_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update a specific goal."""
        try:
            goal_uuid = uuid.UUID(goal_id)
        except ValueError:
            return {"error": "Invalid goal ID format"}

        async for session in get_db():
            goal = await session.get(Goal, goal_uuid)
            if not goal:
                return {"error": GOAL_NOT_FOUND_ERROR}

            # Update goal fields
            for key, value in updates.items():
                if hasattr(goal, key):
                    setattr(goal, key, value)

            await session.commit()
            await session.refresh(goal)

            return {
                "success": True,
                "goal": {
                    "id": str(goal.id),
                    "category": goal.category,
                    "title": goal.title,
                    "description": goal.description,
                    "target_date": (
                        goal.target_date.isoformat()
                        if goal.target_date else None
                    ),
                    "status": goal.status
                }
            }

    @mcp.server.tool()
    async def create_daily_plan(
        self,
        user_id: str,
        goal_id: Optional[str] = None,
        plan_date: Optional[str] = None,
        tasks: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a daily plan for the user."""
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {"error": INVALID_USER_ID_ERROR}

        goal_uuid = None
        if goal_id:
            try:
                goal_uuid = uuid.UUID(goal_id)
            except ValueError:
                return {"error": "Invalid goal ID format"}

        # Parse date
        if plan_date:
            try:
                plan_date_obj = datetime.fromisoformat(plan_date).date()
            except ValueError:
                return {"error": "Invalid date format"}
        else:
            plan_date_obj = datetime.now(timezone.utc).date()

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            daily_plan = DailyPlan(
                user_id=user_uuid,
                goal_id=goal_uuid,
                plan_date=plan_date_obj,
                tasks=tasks or {},
                completed_tasks=[],
                completion_rate=0.0
            )

            session.add(daily_plan)
            await session.commit()
            await session.refresh(daily_plan)

            return {
                "success": True,
                "daily_plan": {
                    "id": str(daily_plan.id),
                    "plan_date": daily_plan.plan_date.isoformat(),
                    "tasks": daily_plan.tasks,
                    "completed_tasks": daily_plan.completed_tasks,
                    "completion_rate": daily_plan.completion_rate
                }
            }

    @mcp.server.tool()
    async def get_daily_plans(
        self,
        user_id: str,
        date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get user's daily plans."""
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            query = (
                session.query(DailyPlan)
                .filter(DailyPlan.user_id == user_uuid)
            )

            if date:
                try:
                    date_obj = datetime.fromisoformat(date).date()
                    query = query.filter(DailyPlan.plan_date == date_obj)
                except ValueError:
                    return {"error": "Invalid date format"}

            result = await session.execute(query)
            plans = result.scalars().all()

            return {
                "daily_plans": [
                    {
                        "id": str(plan.id),
                        "plan_date": plan.plan_date.isoformat(),
                        "tasks": plan.tasks,
                        "completed_tasks": plan.completed_tasks,
                        "completion_rate": plan.completion_rate,
                        "created_at": plan.created_at.isoformat()
                    }
                    for plan in plans
                ]
            }

    @mcp.server.tool()
    async def update_daily_plan(
        self,
        plan_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update a daily plan."""
        try:
            plan_uuid = uuid.UUID(plan_id)
        except ValueError:
            return {"error": "Invalid plan ID format"}

        async for session in get_db():
            plan = await session.get(DailyPlan, plan_uuid)
            if not plan:
                return {"error": "Daily plan not found"}

            # Update plan fields
            for key, value in updates.items():
                if hasattr(plan, key):
                    setattr(plan, key, value)

            await session.commit()
            await session.refresh(plan)

            return {
                "success": True,
                "daily_plan": {
                    "id": str(plan.id),
                    "plan_date": plan.plan_date.isoformat(),
                    "tasks": plan.tasks,
                    "completed_tasks": plan.completed_tasks,
                    "completion_rate": plan.completion_rate
                }
            }


# Global server instance
goal_management_server = GoalManagementServer()


async def run_goal_management_server():
    """Run the goal management MCP server."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await goal_management_server.server.run(
            read_stream,
            write_stream,
            goal_management_server.server.create_initialization_options()
        )
