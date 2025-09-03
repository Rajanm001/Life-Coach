"""Database models for Zoe AI Life Coach."""
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    JSON, Date, DateTime, Float, ForeignKey, Integer, String, Text, Boolean
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database.database import Base

# Table name constants
USERS_TABLE = "users"
GOALS_TABLE = "goals"
DAILY_PLANS_TABLE = "daily_plans"
CONVERSATIONS_TABLE = "conversations"
REMINDERS_TABLE = "reminders"
PROGRESS_ENTRIES_TABLE = "progress_entries"
NOTIFICATIONS_TABLE = "notifications"


class User(Base):
    """User model for storing user information and preferences."""

    __tablename__ = USERS_TABLE

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False
    )
    phone_number: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(100))
    lifestyle: Mapped[Optional[str]] = mapped_column(String(50))
    timezone: Mapped[Optional[str]] = mapped_column(String(50))
    telegram_id: Mapped[Optional[int]] = mapped_column(
        Integer, unique=True, nullable=True
    )
    telegram_username: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    preferences: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    goals: Mapped[List["Goal"]] = relationship(back_populates="user")
    daily_plans: Mapped[List["DailyPlan"]] = relationship(
        back_populates="user"
    )
    conversations: Mapped[List["Conversation"]] = relationship(
        back_populates="user"
    )
    reminders: Mapped[List["Reminder"]] = relationship(
        back_populates="user"
    )


class Goal(Base):
    """Goal model for storing user goals and objectives."""

    __tablename__ = GOALS_TABLE

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey(USERS_TABLE + ".id"), nullable=False
    )
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    target_date: Mapped[Optional[datetime]] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="active")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="goals")
    daily_plans: Mapped[List["DailyPlan"]] = relationship(
        back_populates="goal"
    )
    reminders: Mapped[List["Reminder"]] = relationship(
        back_populates="goal"
    )


class DailyPlan(Base):
    """Daily plan model for storing daily task plans."""

    __tablename__ = DAILY_PLANS_TABLE

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey(USERS_TABLE + ".id"), nullable=False
    )
    goal_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey(GOALS_TABLE + ".id")
    )
    plan_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    tasks: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    completed_tasks: Mapped[List[str]] = mapped_column(JSON, default=list)
    completion_rate: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="daily_plans")
    goal: Mapped[Optional["Goal"]] = relationship(back_populates="daily_plans")


class Conversation(Base):
    """Conversation model for storing chat history."""

    __tablename__ = CONVERSATIONS_TABLE

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey(USERS_TABLE + ".id"), nullable=False
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    sender: Mapped[str] = mapped_column(
        String(10), nullable=False
    )  # 'user' or 'zoe'
    intent: Mapped[Optional[str]] = mapped_column(String(50))
    context: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    platform: Mapped[str] = mapped_column(
        String(20), default="web"
    )  # 'whatsapp' or 'telegram'
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="conversations")


class Reminder(Base):
    """Reminder model for storing scheduled reminders."""

    __tablename__ = REMINDERS_TABLE

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey(USERS_TABLE + ".id"), nullable=False
    )
    goal_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey(GOALS_TABLE + ".id")
    )
    reminder_type: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    scheduled_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="reminders")
    goal: Mapped[Optional["Goal"]] = relationship(back_populates="reminders")


class ProgressEntry(Base):
    """Progress entry model for tracking goal progress."""

    __tablename__ = PROGRESS_ENTRIES_TABLE

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey(USERS_TABLE + ".id"), nullable=False
    )
    goal_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey(GOALS_TABLE + ".id"), nullable=False
    )
    date: Mapped[datetime] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship()
    goal: Mapped["Goal"] = relationship()


class Notification(Base):
    """Notification model for storing scheduled notifications."""

    __tablename__ = NOTIFICATIONS_TABLE

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey(USERS_TABLE + ".id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    scheduled_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    sent_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    platform: Mapped[str] = mapped_column(String(20), nullable=False)
    notification_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSON
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship()
