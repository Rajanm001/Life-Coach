"""Goals management API routes."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

from ...database.database import get_db
from ...models.models import Goal, User

router = APIRouter()

# Constants
GOAL_NOT_FOUND_ERROR = "Goal not found"
ACCESS_DENIED_ERROR = "Access denied"


class GoalCreate(BaseModel):
    """Goal creation request model."""
    category: str
    title: str
    description: str | None = None
    target_date: str | None = None


class GoalResponse(BaseModel):
    """Goal response model."""
    id: str
    category: str
    title: str
    description: str | None
    target_date: str | None
    status: str


@router.post("/", response_model=GoalResponse)
async def create_goal(
    goal_data: GoalCreate,
    user_id: str,  # This would come from auth in real implementation
    db: AsyncSession = Depends(get_db)
):
    """Create a new goal for a user."""
    # Verify user exists
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    goal = Goal(
        user_id=uuid.UUID(user_id),
        category=goal_data.category,
        title=goal_data.title,
        description=goal_data.description,
        target_date=goal_data.target_date,
        status="active"
    )

    db.add(goal)
    await db.commit()
    await db.refresh(goal)

    return GoalResponse(
        id=str(goal.id),
        category=goal.category,
        title=goal.title,
        description=goal.description,
        target_date=goal.target_date.isoformat() if goal.target_date else None,
        status=goal.status
    )


@router.get("/", response_model=List[GoalResponse])
async def get_user_goals(
    user_id: str,  # This would come from auth in real implementation
    status: Optional[str] = None,
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get user's goals with optional filtering."""
    query = db.query(Goal).filter(Goal.user_id == uuid.UUID(user_id))

    if status:
        query = query.filter(Goal.status == status)
    if category:
        query = query.filter(Goal.category == category)

    result = await db.execute(query)
    goals = result.scalars().all()

    return [
        GoalResponse(
            id=str(goal.id),
            category=goal.category,
            title=goal.title,
            description=goal.description,
            target_date=(
                goal.target_date.isoformat() if goal.target_date else None
            ),
            status=goal.status
        )
        for goal in goals
    ]


@router.get("/{goal_id}", response_model=GoalResponse)
async def get_goal(
    goal_id: str,
    user_id: str,  # This would come from auth in real implementation
    db: AsyncSession = Depends(get_db)
):
    """Get a specific goal."""
    goal = await db.get(Goal, goal_id)
    if not goal:
        raise HTTPException(status_code=404, detail=GOAL_NOT_FOUND_ERROR)

    # Verify goal belongs to user
    if str(goal.user_id) != user_id:
        raise HTTPException(status_code=403, detail=ACCESS_DENIED_ERROR)

    return GoalResponse(
        id=str(goal.id),
        category=goal.category,
        title=goal.title,
        description=goal.description,
        target_date=goal.target_date.isoformat() if goal.target_date else None,
        status=goal.status
    )


@router.put("/{goal_id}", response_model=GoalResponse)
async def update_goal(
    goal_id: str,
    goal_data: GoalCreate,
    user_id: str,  # This would come from auth in real implementation
    db: AsyncSession = Depends(get_db)
):
    """Update a goal."""
    goal = await db.get(Goal, goal_id)
    if not goal:
        raise HTTPException(status_code=404, detail=GOAL_NOT_FOUND_ERROR)

    # Verify goal belongs to user
    if str(goal.user_id) != user_id:
        raise HTTPException(status_code=403, detail=ACCESS_DENIED_ERROR)

    # Update fields
    for field, value in goal_data.dict(exclude_unset=True).items():
        setattr(goal, field, value)

    await db.commit()
    await db.refresh(goal)

    return GoalResponse(
        id=str(goal.id),
        category=goal.category,
        title=goal.title,
        description=goal.description,
        target_date=goal.target_date.isoformat() if goal.target_date else None,
        status=goal.status
    )


@router.delete("/{goal_id}")
async def delete_goal(
    goal_id: str,
    user_id: str,  # This would come from auth in real implementation
    db: AsyncSession = Depends(get_db)
):
    """Delete a goal."""
    goal = await db.get(Goal, goal_id)
    if not goal:
        raise HTTPException(status_code=404, detail=GOAL_NOT_FOUND_ERROR)

    # Verify goal belongs to user
    if str(goal.user_id) != user_id:
        raise HTTPException(status_code=403, detail=ACCESS_DENIED_ERROR)

    await db.delete(goal)
    await db.commit()

    return {"message": "Goal deleted successfully"}
