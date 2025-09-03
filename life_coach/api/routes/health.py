"""Health check API routes."""
from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from ...database.database import get_db

router = APIRouter()

SERVICE_NAME = "Zoe AI Life Coach"
SERVICE_VERSION = "0.1.0"


@router.get("/")
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "service": SERVICE_NAME,
        "version": SERVICE_VERSION
    }


@router.get("/database")
async def database_health_check(db: AsyncSession = Depends(get_db)):
    """Database health check endpoint."""
    try:
        # Simple query to test database connection
        result = await db.execute(text("SELECT 1"))
        result.fetchone()

        return {
            "status": "healthy",
            "database": "connected",
            "service": SERVICE_NAME
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "service": SERVICE_NAME
        }


@router.get("/detailed")
async def detailed_health_check(db: AsyncSession = Depends(get_db)):
    """Detailed health check with component status."""
    health_status = {
        "status": "healthy",
        "service": SERVICE_NAME,
        "version": SERVICE_VERSION,
        "components": {}
    }

    # Database check
    try:
        result = await db.execute(text("SELECT 1"))
        result.fetchone()
        health_status["components"]["database"] = "healthy"
    except Exception as e:
        health_status["components"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"

    # Add more component checks here as they are implemented
    # - LangGraph workflow
    # - MCP servers
    # - External APIs
    # - Redis
    # - etc.

    return health_status
