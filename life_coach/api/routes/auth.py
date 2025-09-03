"""Authentication routes for user registration and login."""
from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel, EmailStr

from ...database.database import get_db
from ...models.models import User
from ...auth.auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    get_password_hash
)

router = APIRouter()


class UserCreate(BaseModel):
    """User creation schema."""
    email: EmailStr
    phone_number: str
    password: str
    name: str | None = None
    lifestyle: str | None = None
    timezone: str | None = None


class UserResponse(BaseModel):
    """User response schema."""
    id: str
    email: str
    phone_number: str
    name: str | None
    lifestyle: str | None
    timezone: str | None
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Token data schema."""
    username: str | None = None


@router.post("/register", response_model=UserResponse)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Register a new user."""
    # Check if user already exists
    existing_user = await db.execute(
        select(User).where(
            (User.email == user_data.email) |
            (User.phone_number == user_data.phone_number)
        )
    )
    if existing_user.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email or phone number already exists"
        )

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        phone_number=user_data.phone_number,
        hashed_password=hashed_password,
        name=user_data.name,
        lifestyle=user_data.lifestyle,
        timezone=user_data.timezone
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    return {
        "id": str(db_user.id),
        "email": db_user.email,
        "phone_number": db_user.phone_number,
        "name": db_user.name,
        "lifestyle": db_user.lifestyle,
        "timezone": db_user.timezone,
        "is_active": db_user.is_active
    }


@router.post("/login", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Login user and return access token."""
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )

    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
async def read_users_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Get current user information."""
    return current_user
