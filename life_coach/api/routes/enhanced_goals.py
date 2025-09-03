"""Enhanced goal planning API routes."""
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.database import get_db
from ...agents.enhanced_goal_planner import enhanced_goal_planner
from ...models.models import Goal, User
from ...auth.auth import get_current_user

router = APIRouter()


class GoalPlanRequest(BaseModel):
    """Request model for enhanced goal planning."""
    goal: str
    context: Dict[str, Any] = {}


class GoalPlanResponse(BaseModel):
    """Response model for enhanced goal planning."""
    smart_goal: Dict[str, str]
    category: str
    priority: str
    milestones: List[Dict[str, Any]]
    success_probability: float
    motivation_factors: List[str]
    potential_obstacles: List[str]
    accountability_measures: List[str]
    total_timeline_days: int


@router.post("/enhanced-plan", response_model=GoalPlanResponse)
async def create_enhanced_goal_plan(
    request: GoalPlanRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Create an enhanced goal plan with advanced algorithms."""
    try:
        # Verify user exists
        user = await db.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Create comprehensive goal plan
        goal_plan = await enhanced_goal_planner.create_comprehensive_goal_plan(
            user_goal=request.goal,
            user_context=request.context,
            user_history={}  # Could be populated from user's past goals
        )

        # Save the goal to database
        db_goal = Goal(
            user_id=user.id,
            category=goal_plan.category.value,
            title=goal_plan.goal.specific,
            description=goal_plan.goal.relevant,
            target_date=goal_plan.goal.time_bound,
            status="active"
        )
        db.add(db_goal)
        await db.commit()
        await db.refresh(db_goal)

        # Return the enhanced goal plan
        return GoalPlanResponse(
            smart_goal={
                "specific": goal_plan.goal.specific,
                "measurable": goal_plan.goal.measurable,
                "achievable": goal_plan.goal.achievable,
                "relevant": goal_plan.goal.relevant,
                "time_bound": goal_plan.goal.time_bound
            },
            category=goal_plan.category.value,
            priority=goal_plan.priority.value,
            milestones=[
                {
                    "title": m.title,
                    "description": m.description,
                    "target_date": m.target_date.isoformat(),
                    "success_criteria": m.success_criteria,
                    "resources_needed": m.resources_needed,
                    "estimated_effort": m.estimated_effort
                }
                for m in goal_plan.milestones
            ],
            success_probability=goal_plan.success_probability,
            motivation_factors=goal_plan.motivation_factors,
            potential_obstacles=goal_plan.potential_obstacles,
            accountability_measures=goal_plan.accountability_measures,
            total_timeline_days=goal_plan.total_timeline.days
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating enhanced goal plan: {str(e)}"
        )


@router.get("/categories")
async def get_goal_categories() -> Dict[str, List[str]]:
    """Get available goal categories and priorities."""
    from ...agents.enhanced_goal_planner import GoalCategory, GoalPriority

    return {
        "categories": [cat.value for cat in GoalCategory],
        "priorities": [pri.value for pri in GoalPriority]
    }


@router.post("/optimize/{goal_id}")
async def optimize_goal_plan(
    goal_id: str,
    feedback: Dict[str, Any],
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Optimize an existing goal plan based on user feedback."""
    try:
        # Get the goal from database
        goal = await db.get(Goal, goal_id)
        if not goal:
            raise HTTPException(status_code=404, detail="Goal not found")

        # Verify goal belongs to user
        if str(goal.user_id) != user_id:
            raise HTTPException(status_code=403, detail="Access denied")

        # For now, return a placeholder response
        # In a full implementation, this would reconstruct the goal plan
        # and optimize it based on feedback
        return {
            "message": "Goal optimization feature coming soon",
            "goal_id": goal_id,
            "feedback_received": feedback
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error optimizing goal plan: {str(e)}"
        )
