"""Webhook endpoint for Telegram bot."""
from fastapi import APIRouter, Request, HTTPException
from telegram import Update
import json

from ...messaging.telegram_bot import telegram_bot


router = APIRouter()


@router.post("/telegram")
async def telegram_webhook(request: Request):
    """Handle Telegram webhook updates."""
    try:
        # Get the raw request body
        body = await request.body()
        update_data = json.loads(body.decode('utf-8'))

        # Create Update object
        update = Update.de_json(update_data, telegram_bot.application.bot)

        # Process the update
        await telegram_bot.application.process_update(update)

        return {"status": "ok"}

    except Exception as e:
        print(f"Error processing Telegram webhook: {e}")
        raise HTTPException(status_code=500,
                           detail="Webhook processing failed")


@router.get("/telegram")
async def telegram_webhook_info():
    """Get webhook information for debugging."""
    if not telegram_bot.application:
        return {"status": "bot_not_initialized"}

    try:
        webhook_info = await telegram_bot.application.bot.get_webhook_info()
        return {
            "url": webhook_info.url,
            "has_custom_certificate": webhook_info.has_custom_certificate,
            "pending_update_count": webhook_info.pending_update_count,
            "max_connections": webhook_info.max_connections
        }
    except Exception as e:
        return {"error": str(e)}

