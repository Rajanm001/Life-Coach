"""Main FastAPI application for Zoe AI Life Coach."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .config.settings import settings
from .database.database import create_tables
from .api.routes import (
    users, goals, chat, health, webhooks, auth,
    enhanced_goals, progress, reminders
)
from .auth.auth import get_current_user
from .models.models import User


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Starting Zoe AI Life Coach...")
    await create_tables()
    print("Database tables created/verified")

    # Don't start the bot automatically - let it be started manually
    # or through a separate process for development
    print("Telegram bot can be started separately for development")

    yield

    # Shutdown
    print("Shutting down Zoe AI Life Coach...")
    print("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Zoe AI Life Coach",
    description=(
        "Agentic AI system for personalized coaching "
        "using LangGraph and MCP"
    ),
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(
    users.router,
    prefix="/api/v1/users",
    tags=["users"]
)

app.include_router(
    goals.router,
    prefix="/api/v1/goals",
    tags=["goals"]
)

app.include_router(
    chat.router,
    prefix="/api/v1/chat",
    tags=["chat"]
)

app.include_router(
    health.router,
    prefix="/api/v1/health",
    tags=["health"]
)

app.include_router(
    webhooks.router,
    prefix="/api/v1",
    tags=["webhooks"]
)

app.include_router(
    auth.router,
    prefix="/api/v1/auth",
    tags=["auth"]
)

app.include_router(
    enhanced_goals.router,
    prefix="/api/v1/goals",
    tags=["enhanced-goals"]
)

app.include_router(
    progress.router,
    prefix="/api/v1",
    tags=["progress"]
)

app.include_router(
    reminders.router,
    prefix="/api/v1",
    tags=["reminders"]
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Zoe AI Life Coach",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/api/v1/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user information."""
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "name": current_user.name,
        "phone_number": current_user.phone_number
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
