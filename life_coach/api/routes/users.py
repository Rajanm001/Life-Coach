"""User management API routes."""
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.database import get_db
from ...models.models import User

router = APIRouter()


class UserCreate(BaseModel):
    """User creation request model."""
    phone_number: str
    name: str | None = None
    lifestyle: str | None = None
    timezone: str | None = None
    preferences: Dict[str, Any] | None = None


class UserResponse(BaseModel):
    """User response model."""
    id: str
    phone_number: str
    name: str | None
    lifestyle: str | None
    timezone: str | None
    preferences: Dict[str, Any] | None


@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new user."""
    # Check if user already exists
    existing = await db.execute(
        db.query(User).filter(User.phone_number == user_data.phone_number)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail="User with this phone number already exists"
        )

    user = User(
        phone_number=user_data.phone_number,
        name=user_data.name,
        lifestyle=user_data.lifestyle,
        timezone=user_data.timezone,
        preferences=user_data.preferences or {}
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=str(user.id),
        phone_number=user.phone_number,
        name=user.name,
        lifestyle=user.lifestyle,
        timezone=user.timezone,
        preferences=user.preferences
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get user by ID."""
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return UserResponse(
        id=str(user.id),
        phone_number=user.phone_number,
        name=user.name,
        lifestyle=user.lifestyle,
        timezone=user.timezone,
        preferences=user.preferences
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Update user information."""
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update fields
    for field, value in user_data.dict(exclude_unset=True).items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=str(user.id),
        phone_number=user.phone_number,
        name=user.name,
        lifestyle=user.lifestyle,
        timezone=user.timezone,
        preferences=user.preferences
    )
