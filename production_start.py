#!/usr/bin/env python3
"""
ZOE AI Life Coach - Production Startup Script for InfinityFree
Optimized for shared hosting environments
"""
import os
import sys
import asyncio
import logging
from pathlib import Path

# Add current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Configure logging for production
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('zoe_bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Main startup function for production environment"""
    try:
        logger.info("🌟 Starting ZOE AI Life Coach Bot on InfinityFree...")
        
        # Import and start the bot
        from life_coach.messaging.telegram_bot_clean import UltimateZoeAI
        
        # Create bot instance
        bot = UltimateZoeAI()
        
        # Start the bot
        logger.info("🚀 Initializing bot components...")
        await bot.start_bot()
        
    except ImportError as e:
        logger.error(f"Failed to import bot modules: {e}")
        logger.error("Make sure all dependencies are installed")
        return False
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def check_environment():
    """Check if all required environment variables are set"""
    required_vars = [
        'TELEGRAM_BOT_TOKEN',
        'OPENAI_API_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {missing_vars}")
        return False
    
    return True

if __name__ == "__main__":
    print("🌟 ZOE AI Life Coach - Production Startup 🌟")
    
    # Check environment
    if not check_environment():
        print("❌ Environment check failed. Please set required variables.")
        sys.exit(1)
    
    # Start the bot
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Critical error: {e}")
        sys.exit(1)
