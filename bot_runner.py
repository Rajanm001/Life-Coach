#!/usr/bin/env python3
"""Simple Telegram bot runner for Zoe AI Life Coach."""
import asyncio
import logging
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

from life_coach.messaging.telegram_bot import TelegramBotService


async def main():
    """Run the Telegram bot with a fresh event loop."""
    print("🚀 Starting Zoe AI Telegram Bot...")
    print("📱 Bot will be available at: @Zeoai_bot")
    print("💡 Press Ctrl+C to stop the bot")
    print()

    # Create a new bot service instance
    bot_service = TelegramBotService()

    try:
        await bot_service.start_bot()
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Bot error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n👋 Bot shutdown complete")
        sys.exit(0)
