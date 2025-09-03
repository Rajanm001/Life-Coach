"""API routes for progress tracking and analytics."""
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.database import get_db
from ...agents.progress_tracker import AccountabilityAgent
from ...models.models import User
from ...auth.auth import get_current_user

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("/metrics")
async def get_progress_metrics(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get comprehensive progress metrics for the current user."""
    try:
        async with AccountabilityAgent() as agent:
            metrics = await agent.get_progress_metrics(str(user.id))
            return {"metrics": metrics.__dict__}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve progress metrics: {str(e)}"
        )


@router.get("/goals")
async def get_goal_progress(
    goal_id: Optional[str] = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get detailed progress information for user goals."""
    try:
        async with AccountabilityAgent() as agent:
            progress_list = await agent.get_goal_progress(
                str(user.id), goal_id
            )
            return {"goals": [gp.__dict__ for gp in progress_list]}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve goal progress: {str(e)}"
        )


@router.get("/trends")
async def get_progress_trends(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get trend analysis for user progress."""
    try:
        async with AccountabilityAgent() as agent:
            trends = await agent.get_trend_analysis(str(user.id))
            return {"trends": trends.__dict__}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve trend analysis: {str(e)}"
        )


@router.get("/report")
async def get_progress_report(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get a comprehensive progress report."""
    try:
        async with AccountabilityAgent() as agent:
            report = await agent.generate_progress_report(str(user.id))
            return report
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate progress report: {str(e)}"
        )


@router.get("/dashboard")
async def get_progress_dashboard(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get dashboard data combining metrics, trends, and recent goals."""
    try:
        async with AccountabilityAgent() as agent:
            # Get all data in parallel
            metrics = await agent.get_progress_metrics(str(user.id))
            trends = await agent.get_trend_analysis(str(user.id))
            goal_progress = await agent.get_goal_progress(str(user.id))

            # Limit to top 5 goals for dashboard
            if len(goal_progress) > 5:
                top_goals = goal_progress[:5]
            else:
                top_goals = goal_progress

            return {
                "metrics": metrics.__dict__,
                "trends": trends.__dict__,
                "recent_goals": [gp.__dict__ for gp in top_goals],
                "generated_at": metrics.__dict__.get("generated_at", None)
            }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve dashboard data: {str(e)}"
        )


@router.get("/streaks")
async def get_streak_info(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get streak information and statistics."""
    try:
        async with AccountabilityAgent() as agent:
            # Get metrics which includes streak information
            metrics = await agent.get_progress_metrics(str(user.id))

            # Get goal-specific streaks
            goal_progress = await agent.get_goal_progress(str(user.id))

            goal_streaks = [
                {
                    "goal_id": gs.goal_id,
                    "title": gs.title,
                    "streak_days": gs.streak_days
                }
                for gs in goal_progress
                if gs.streak_days > 0
            ]

            longest_streak = max(
                [gs["streak_days"] for gs in goal_streaks],
                default=0
            )

            return {
                "overall_streak": metrics.streak_days,
                "goal_streaks": goal_streaks,
                "longest_goal_streak": longest_streak
            }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve streak information: {str(e)}"
        )


@router.get("/insights")
async def get_progress_insights(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get AI-powered insights and recommendations."""
    try:
        async with AccountabilityAgent() as agent:
            trends = await agent.get_trend_analysis(str(user.id))
            metrics = await agent.get_progress_metrics(str(user.id))

            insights = {
                "performance_level": _calculate_performance_level(metrics),
                "trend_direction": trends.overall_trend,
                "consistency_score": trends.consistency_score,
                "recommendations": trends.recommendations,
                "peak_days": trends.peak_performance_days,
                "challenging_days": trends.low_performance_days,
                "goal_distribution": metrics.goal_categories
            }

            return {"insights": insights}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate insights: {str(e)}"
        )


def _calculate_performance_level(metrics) -> str:
    """Calculate overall performance level based on metrics."""
    completion_rate = metrics.completion_rate
    streak_days = metrics.streak_days
    overdue_goals = metrics.overdue_goals

    if completion_rate >= 80 and streak_days >= 7 and overdue_goals == 0:
        return "excellent"
    elif completion_rate >= 60 and streak_days >= 3:
        return "good"
    elif completion_rate >= 40 or streak_days >= 1:
        return "fair"
    else:
        return "needs_improvement"
