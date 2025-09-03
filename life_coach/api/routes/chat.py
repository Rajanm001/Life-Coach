"""Chat API routes for interacting with Zoe AI."""
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.database import get_db
from ...auth.auth import get_current_user
from ...agents.coaching_workflow import process_user_message
from ...models.models import Conversation, User

router = APIRouter()


class ChatRequest(BaseModel):
    """Chat message request model."""
    message: str
    context: Dict[str, Any] | None = None


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    intent: str
    actions: list
    context: Dict[str, Any]


@router.post("/", response_model=ChatResponse)
async def chat_with_zoe(
    chat_data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a message to Zoe AI and get a response."""
    try:
        # Process message through coaching workflow
        result = process_user_message(
            user_id=str(current_user.id),
            message=chat_data.message,
            context=chat_data.context
        )

        # Save conversation to database
        conversation = Conversation(
            user_id=current_user.id,
            message=chat_data.message,
            sender="user",
            intent=result.get("intent", ""),
            context=chat_data.context or {},
            platform="api"
        )
        db.add(conversation)

        # Save Zoe's response
        zoe_response = Conversation(
            user_id=current_user.id,
            message=result.get("response", ""),
            sender="zoe",
            intent=result.get("intent", ""),
            context=result.get("context", {}),
            platform="api"
        )
        db.add(zoe_response)

        await db.commit()

        return ChatResponse(
            response=result.get("response", ""),
            intent=result.get("intent", ""),
            actions=result.get("actions", []),
            context=result.get("context", {})
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing message: {str(e)}"
        )


@router.get("/history")
async def get_chat_history(
    current_user: User = Depends(get_current_user),
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """Get user's chat history."""
    from sqlalchemy.future import select

    result = await db.execute(
        select(Conversation)
        .filter(Conversation.user_id == current_user.id)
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
