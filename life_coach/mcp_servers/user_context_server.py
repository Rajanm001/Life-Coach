"""User Context MCP Server for managing user profiles and preferences."""
from typing import Any, Dict, Optional
import uuid

from mcp.server import Server
import mcp.server

from ..database.database import get_db
from ..models.models import User, Conversation

# Constants
INVALID_USER_ID_ERROR = "Invalid user ID format"
USER_NOT_FOUND_ERROR = "User not found"


class UserContextServer:
    """MCP Server for managing user context and profiles."""

    def __init__(self):
        self.server = Server("user-context")

    @mcp.server.tool()
    async def get_user_profile(
        self,
        user_id: str
    ) -> Dict[str, Any]:
        """Retrieve user profile and preferences."""
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            return {
                "id": str(user.id),
                "phone_number": user.phone_number,
                "name": user.name,
                "lifestyle": user.lifestyle,
                "timezone": user.timezone,
                "preferences": user.preferences,
                "created_at": user.created_at.isoformat(),
                "updated_at": user.updated_at.isoformat()
            }

    @mcp.server.tool()
    async def update_user_context(
        self,
        user_id: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update user context and preferences."""
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            # Update user fields
            for key, value in context.items():
                if hasattr(user, key):
                    setattr(user, key, value)

            await session.commit()
            return {"success": True, "message": "User context updated"}

    @mcp.server.tool()
    async def get_conversation_history(
        self,
        user_id: str,
        limit: int = 10
    ) -> Dict[str, Any]:
        """Get recent conversation history."""
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            result = await session.execute(
                session.query(Conversation)
                .filter(Conversation.user_id == user_uuid)
                .order_by(Conversation.created_at.desc())
                .limit(limit)
            )
            conversations = result.scalars().all()

            return {
                "conversations": [
                    {
                        "id": str(conv.id),
                        "message": conv.message,
                        "sender": conv.sender,
                        "intent": conv.intent,
                        "context": conv.context,
                        "platform": conv.platform,
                        "created_at": conv.created_at.isoformat()
                    }
                    for conv in conversations
                ]
            }

    @mcp.server.tool()
    async def create_user(
        self,
        phone_number: str,
        name: Optional[str] = None,
        lifestyle: Optional[str] = None,
        timezone: Optional[str] = None,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a new user profile."""
        async for session in get_db():
            # Check if user already exists
            existing = await session.execute(
                session.query(User).filter(User.phone_number == phone_number)
            )
            if existing.scalar_one_or_none():
                return {"error": "User with this phone number already exists"}

            user = User(
                phone_number=phone_number,
                name=name,
                lifestyle=lifestyle,
                timezone=timezone,
                preferences=preferences or {}
            )

            session.add(user)
            await session.commit()
            await session.refresh(user)

            return {
                "success": True,
                "user_id": str(user.id),
                "message": "User created successfully"
            }

    @mcp.server.tool()
    async def search_users(
        self,
        query: str,
        limit: int = 10
    ) -> Dict[str, Any]:
        """Search users by name or phone number."""
        async for session in get_db():
            result = await session.execute(
                session.query(User)
                .filter(
                    (User.name.ilike(f"%{query}%")) |
                    (User.phone_number.ilike(f"%{query}%"))
                )
                .limit(limit)
            )
            users = result.scalars().all()

            return {
                "users": [
                    {
                        "id": str(user.id),
                        "phone_number": user.phone_number,
                        "name": user.name,
                        "lifestyle": user.lifestyle
                    }
                    for user in users
                ]
            }


# Global server instance
user_context_server = UserContextServer()


async def run_user_context_server():
    """Run the user context MCP server."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await user_context_server.server.run(
            read_stream,
            write_stream,
            user_context_server.server.create_initialization_options()
        )
