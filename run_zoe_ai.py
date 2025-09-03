#!/usr/bin/env python3
"""
🌟 ZOE AI Ultimate Life Coach Bot Runner 🌟
"""

import asyncio
import logging
from life_coach.messaging.telegram_bot_clean import telegram_bot

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def main():
    """Main entry point for the cosmic life coach"""
    try:
        print("🌟✨ Initializing ZOE AI - The Ultimate Cosmic Life Coach! ✨🌟")
        print("🚀 Preparing 10 specialized agents for world-class coaching...")
        print("💫 Get ready for the most advanced life transformation experience!")
        print()
        
        await telegram_bot.start_bot()
        
    except KeyboardInterrupt:
        print("\n🌟 ZOE AI is gracefully shutting down...")
        await telegram_bot.stop_bot()
        print("✨ Until next time, beautiful soul! ✨")
    except Exception as e:
        print(f"❌ Error starting ZOE AI: {e}")
        logging.error(f"Bot startup error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        if "This event loop is already running" in str(e):
            # Handle Jupyter/notebook environments
            import nest_asyncio
            nest_asyncio.apply()
            asyncio.run(main())
        else:
            raise e
