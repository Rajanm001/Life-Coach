#!/usr/bin/env python3
"""Standalone Telegram bot runner for Zoe AI Life Coach."""
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from life_coach.messaging.telegram_bot import telegram_bot


def main():
    """Run the Telegram bot."""
    print("Starting Telegram bot...")
    try:
        # Use the synchronous run_polling method
        telegram_bot.application.run_polling()
    except KeyboardInterrupt:
        print("Bot stopped by user")
    except Exception as e:
        print(f"Bot error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
