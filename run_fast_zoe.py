"""
Fast ZOE AI Life Coach Bot Runner
Optimized for lightning-fast responses
"""
import asyncio
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from life_coach.messaging.telegram_bot_fast import fast_zoe_bot

async def main():
    """Run the fast ZOE AI bot"""
    try:
        print("🚀 Starting Fast ZOE AI Life Coach Bot...")
        print("⚡ Optimized for instant responses!")
        print("🌟 ZOE will introduce herself immediately after 'Hi'!")
        await fast_zoe_bot.start_bot()
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
