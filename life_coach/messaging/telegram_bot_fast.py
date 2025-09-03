"""
ZOE AI Life Coach - Optimized Fast Version
Ultra-fast responses with immediate ZOE introduction
"""
import asyncio
import logging
import os
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class AgentType(Enum):
    INFO_COLLECTION = "info_collection"
    RESEARCH = "research"
    PLANNING = "planning"
    REMINDERS = "reminders"
    MOTIVATION = "motivation"
    CALIBRATION = "calibration"
    ADJUSTMENT = "adjustment"

@dataclass
class UserProfile:
    goals: List[str] = None
    schedule: Dict = None
    motivations: List[str] = None
    progress: Dict = None
    
    def __post_init__(self):
        if self.goals is None:
            self.goals = []
        if self.schedule is None:
            self.schedule = {}
        if self.motivations is None:
            self.motivations = []
        if self.progress is None:
            self.progress = {}

class FastZoeAI:
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN", "your-bot-token-here")
        self.application = None
        self.user_profiles: Dict[str, UserProfile] = {}
        self.agent_memories: Dict[str, Dict[AgentType, List]] = {}
        
    def initialize_application(self):
        """Initialize bot application with minimal setup"""
        try:
            self.application = Application.builder().token(self.token).build()
            
            # Fast command handlers
            self.application.add_handler(CommandHandler("start", self.fast_welcome))
            self.application.add_handler(CommandHandler("help", self.fast_welcome))
            
            # Agent commands
            self.application.add_handler(CommandHandler("collect", self.info_collection_agent))
            self.application.add_handler(CommandHandler("research", self.deep_research_agent))
            self.application.add_handler(CommandHandler("plan", self.plan_creation_agent))
            self.application.add_handler(CommandHandler("remind", self.reminder_agent))
            self.application.add_handler(CommandHandler("motivation", self.motivation_agent))
            self.application.add_handler(CommandHandler("calibrate", self.weekly_calibration_agent))
            self.application.add_handler(CommandHandler("adjust", self.plan_adjustment_agent))
            
            # Callback and message handlers
            self.application.add_handler(CallbackQueryHandler(self.handle_callbacks))
            self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.fast_conversation))
            
            logger.info("🌟 Fast ZOE AI Bot Initialized! 🌟")
            
        except Exception as e:
            logger.error(f"Failed to initialize application: {e}")
            self.application = None

    async def fast_welcome(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Lightning fast welcome with ZOE introduction"""
        user = update.effective_user
        user_id = str(user.id)
        
        # Quick initialization
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = UserProfile()
            self.agent_memories[user_id] = {agent: [] for agent in AgentType}
        
        welcome_message = (
            f"Hi {user.first_name}! 👋\n\n"
            "I am <b>ZOE AI Life Coach</b> - your personal transformation specialist! 🌟\n\n"
            "I have 7 specialized agents ready to help you achieve your goals:\n\n"
            "🧠 <b>Info Collection</b> → /collect - Know your goals\n"
            "🔬 <b>Research</b> → /research - Find best methods\n"
            "📋 <b>Planning</b> → /plan - Create your roadmap\n"
            "⏰ <b>Reminders</b> → /remind - Keep you on track\n"
            "💪 <b>Motivation</b> → /motivation - Fuel your fire\n"
            "📊 <b>Calibration</b> → /calibrate - Weekly check-ins\n"
            "🔄 <b>Adjustment</b> → /adjust - Adapt as needed\n\n"
            "Choose an agent below or use the commands above! 🚀"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("🧠 Info Collection", callback_data="agent_info"),
                InlineKeyboardButton("🔬 Research", callback_data="agent_research")
            ],
            [
                InlineKeyboardButton("📋 Planning", callback_data="agent_plan"),
                InlineKeyboardButton("⏰ Reminders", callback_data="agent_reminder")
            ],
            [
                InlineKeyboardButton("💪 Motivation", callback_data="agent_motivation"),
                InlineKeyboardButton("📊 Calibration", callback_data="agent_calibration")
            ],
            [
                InlineKeyboardButton("🔄 Adjustment", callback_data="agent_adjustment")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(welcome_message, reply_markup=reply_markup, parse_mode="HTML")

    async def fast_conversation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Fast conversation handler with instant ZOE introduction"""
        user = update.effective_user
        message_text = update.message.text.lower()
        
        # Instant ZOE introduction for greetings
        if any(greeting in message_text for greeting in ['hi', 'hello', 'hey', 'hii', 'helo']):
            intro_message = (
                f"Hi {user.first_name}! 👋\n\n"
                "I am <b>ZOE AI Life Coach</b> - your personal transformation specialist! 🌟\n\n"
                "I'm here to help you achieve your goals, stay motivated, and create the life you want!\n\n"
                "I have 7 specialized agents:\n"
                "🧠 Info Collection → Know your goals\n"
                "🔬 Research → Find best methods\n"
                "📋 Planning → Create your roadmap\n"
                "⏰ Reminders → Keep you on track\n"
                "💪 Motivation → Fuel your fire\n"
                "📊 Calibration → Weekly check-ins\n"
                "🔄 Adjustment → Adapt as needed\n\n"
                "What would you like to work on today?"
            )
            
            keyboard = [
                [
                    InlineKeyboardButton("🎯 Set Goals", callback_data="agent_info"),
                    InlineKeyboardButton("💪 Get Motivated", callback_data="agent_motivation")
                ],
                [
                    InlineKeyboardButton("📋 Create Plan", callback_data="agent_plan"),
                    InlineKeyboardButton("🌟 See All Options", callback_data="main_menu")
                ]
            ]
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(intro_message, reply_markup=reply_markup, parse_mode="HTML")
            return
        
        # Quick responses
        if any(word in message_text for word in ['sad', 'tired', 'stressed']):
            response = f"I hear you, {user.first_name}. Let me help you get back on track! 💙"
            keyboard = [[InlineKeyboardButton("💪 Emergency Motivation", callback_data="agent_motivation")]]
        elif any(word in message_text for word in ['happy', 'excited', 'motivated']):
            response = f"Amazing energy, {user.first_name}! Let's achieve your goals! 🔥"
            keyboard = [[InlineKeyboardButton("🎯 Set Goals", callback_data="agent_info")]]
        else:
            response = f"Thanks for sharing, {user.first_name}! How can I help you grow today? 🌟"
            keyboard = [[InlineKeyboardButton("🌟 Explore Options", callback_data="main_menu")]]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(response, reply_markup=reply_markup, parse_mode="HTML")

    async def handle_callbacks(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Fast callback handler"""
        query = update.callback_query
        await query.answer()
        
        action = query.data
        
        handler_map = {
            "agent_info": self.info_collection_agent,
            "agent_research": self.deep_research_agent,
            "agent_plan": self.plan_creation_agent,
            "agent_reminder": self.reminder_agent,
            "agent_motivation": self.motivation_agent,
            "agent_calibration": self.weekly_calibration_agent,
            "agent_adjustment": self.plan_adjustment_agent,
            "main_menu": self.fast_welcome
        }
        
        if action in handler_map:
            await handler_map[action](update, context)
        else:
            await query.edit_message_text("🌟 Feature coming soon! 🚀")

    # 7 SPECIALIZED AGENTS
    async def info_collection_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Info Collection Agent - Collects user goals, motivations, and schedule"""
        user = update.effective_user
        
        message = (
            "🧠 <b>INFO COLLECTION AGENT ACTIVATED</b> 🧠\n\n"
            f"Hello {user.first_name}! I'm your Info Collection specialist.\n\n"
            "I collect your goals, motivations, and schedule to create the perfect foundation for your success!\n\n"
            "<b>What I can help you with:</b>\n"
            "🎯 Define your goals clearly\n"
            "💝 Understand your deep motivations\n"
            "📅 Map out your available time\n"
            "📊 Assess your current situation\n"
            "🔍 Identify obstacles and opportunities\n\n"
            "What would you like to work on first?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("🎯 Set Goals", callback_data="set_goals"),
                InlineKeyboardButton("💝 Find Motivation", callback_data="find_motivation")
            ],
            [
                InlineKeyboardButton("📅 Schedule Planning", callback_data="schedule_plan"),
                InlineKeyboardButton("📊 Current Assessment", callback_data="assess_current")
            ],
            [
                InlineKeyboardButton("🏠 Back to Main Menu", callback_data="main_menu")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

    async def deep_research_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Deep Research Agent - Finds expert methods and builds research summary"""
        user = update.effective_user
        
        message = (
            "🔬 <b>DEEP RESEARCH AGENT ACTIVATED</b> 🔬\n\n"
            f"Hello {user.first_name}! I'm your Research specialist.\n\n"
            "I find the most effective expert methods and create comprehensive research summaries for your goals!\n\n"
            "<b>What I can research for you:</b>\n"
            "📚 Evidence-based strategies\n"
            "👨‍🔬 Expert methodologies\n"
            "📈 Success patterns and data\n"
            "🧪 Proven techniques\n"
            "📊 Scientific approaches\n\n"
            "What topic would you like me to research?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("💪 Fitness & Health", callback_data="research_fitness"),
                InlineKeyboardButton("🧠 Learning & Skills", callback_data="research_learning")
            ],
            [
                InlineKeyboardButton("💰 Finance & Career", callback_data="research_finance"),
                InlineKeyboardButton("❤️ Relationships", callback_data="research_relationships")
            ],
            [
                InlineKeyboardButton("🎯 Custom Research", callback_data="research_custom"),
                InlineKeyboardButton("🏠 Back to Main Menu", callback_data="main_menu")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

    async def plan_creation_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Plan Creation Agent - Creates personalized plan using research + user info"""
        user = update.effective_user
        
        message = (
            "📋 <b>PLAN CREATION AGENT ACTIVATED</b> 📋\n\n"
            f"Hello {user.first_name}! I'm your Planning specialist.\n\n"
            "I create personalized, step-by-step plans using research data and your personal information!\n\n"
            "<b>What I create for you:</b>\n"
            "📅 Daily action plans\n"
            "🎯 Weekly goal breakdowns\n"
            "📈 Progress milestones\n"
            "⏰ Time-optimized schedules\n"
            "🔄 Flexible adaptation strategies\n\n"
            "What type of plan do you need?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("💪 Fitness Plan", callback_data="plan_fitness"),
                InlineKeyboardButton("📚 Learning Plan", callback_data="plan_learning")
            ],
            [
                InlineKeyboardButton("💰 Financial Plan", callback_data="plan_financial"),
                InlineKeyboardButton("🎯 Goal Achievement Plan", callback_data="plan_goals")
            ],
            [
                InlineKeyboardButton("📅 Daily Routine", callback_data="plan_routine"),
                InlineKeyboardButton("🏠 Back to Main Menu", callback_data="main_menu")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

    async def reminder_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Reminder Agent - Sends reminders at the right time with workout/exercise details"""
        user = update.effective_user
        
        message = (
            "⏰ <b>REMINDER AGENT ACTIVATED</b> ⏰\n\n"
            f"Hello {user.first_name}! I'm your Reminder specialist.\n\n"
            "I send smart reminders at perfect times with detailed workout and exercise instructions!\n\n"
            "<b>What I remind you about:</b>\n"
            "💪 Workout sessions with detailed exercises\n"
            "📚 Study sessions and learning activities\n"
            "💊 Health routines and habits\n"
            "🎯 Goal check-ins and progress reviews\n"
            "⏰ Perfect timing for maximum effectiveness\n\n"
            "What reminders would you like to set up?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("💪 Workout Reminders", callback_data="remind_workout"),
                InlineKeyboardButton("📚 Study Reminders", callback_data="remind_study")
            ],
            [
                InlineKeyboardButton("💊 Health Reminders", callback_data="remind_health"),
                InlineKeyboardButton("🎯 Goal Check-ins", callback_data="remind_goals")
            ],
            [
                InlineKeyboardButton("⏰ Custom Timing", callback_data="remind_custom"),
                InlineKeyboardButton("🏠 Back to Main Menu", callback_data="main_menu")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

    async def motivation_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Motivation Agent - Sends morning/night motivation messages (reminds of the WHY)"""
        user = update.effective_user
        
        message = (
            "💪 <b>MOTIVATION AGENT ACTIVATED</b> 💪\n\n"
            f"Hello {user.first_name}! I'm your Motivation specialist.\n\n"
            "I send powerful morning and night motivation messages that remind you of your WHY!\n\n"
            "<b>What I provide:</b>\n"
            "🌅 Morning motivation to start strong\n"
            "🌙 Evening reflection and encouragement\n"
            "💝 Deep WHY reminders\n"
            "🔥 Instant motivation boosts\n"
            "💪 Strength during tough moments\n\n"
            "What type of motivation do you need right now?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("🌅 Morning Power", callback_data="motiv_morning"),
                InlineKeyboardButton("🌙 Evening Reflection", callback_data="motiv_evening")
            ],
            [
                InlineKeyboardButton("💝 Find Your WHY", callback_data="motiv_why"),
                InlineKeyboardButton("🔥 Instant Boost", callback_data="motiv_boost")
            ],
            [
                InlineKeyboardButton("💪 Overcome Obstacles", callback_data="motiv_overcome"),
                InlineKeyboardButton("🏠 Back to Main Menu", callback_data="main_menu")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

    async def weekly_calibration_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Weekly Calibration Agent - Does Sunday check-in and sets schedule for next week"""
        user = update.effective_user
        
        message = (
            "📊 <b>WEEKLY CALIBRATION AGENT ACTIVATED</b> 📊\n\n"
            f"Hello {user.first_name}! I'm your Calibration specialist.\n\n"
            "I conduct Sunday check-ins and set up your schedule for the next week based on your progress!\n\n"
            "<b>What I do for you:</b>\n"
            "📈 Weekly progress review\n"
            "🎯 Goal achievement analysis\n"
            "📅 Next week's schedule optimization\n"
            "🔄 Strategy adjustments\n"
            "📊 Performance insights\n\n"
            "Let's calibrate your week!"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("📈 Progress Review", callback_data="calib_progress"),
                InlineKeyboardButton("🎯 Goal Analysis", callback_data="calib_goals")
            ],
            [
                InlineKeyboardButton("📅 Next Week Planning", callback_data="calib_planning"),
                InlineKeyboardButton("🔄 Strategy Adjustment", callback_data="calib_strategy")
            ],
            [
                InlineKeyboardButton("📊 Full Calibration", callback_data="calib_full"),
                InlineKeyboardButton("🏠 Back to Main Menu", callback_data="main_menu")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

    async def plan_adjustment_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Plan Adjustment Agent - Instantly adjusts plan based on user feedback"""
        user = update.effective_user
        
        message = (
            "🔄 <b>PLAN ADJUSTMENT AGENT ACTIVATED</b> 🔄\n\n"
            f"Hello {user.first_name}! I'm your Adjustment specialist.\n\n"
            "I instantly adjust your plans based on your feedback and changing circumstances!\n\n"
            "<b>What I adjust for you:</b>\n"
            "⚡ Real-time plan modifications\n"
            "🎯 Goal refinements\n"
            "⏰ Schedule optimizations\n"
            "💪 Difficulty adjustments\n"
            "🔄 Strategy pivots\n\n"
            "What needs adjustment today?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("⚡ Quick Adjustment", callback_data="adjust_quick"),
                InlineKeyboardButton("🎯 Goal Refinement", callback_data="adjust_goals")
            ],
            [
                InlineKeyboardButton("⏰ Schedule Change", callback_data="adjust_schedule"),
                InlineKeyboardButton("💪 Difficulty Level", callback_data="adjust_difficulty")
            ],
            [
                InlineKeyboardButton("🔄 Strategy Pivot", callback_data="adjust_strategy"),
                InlineKeyboardButton("🏠 Back to Main Menu", callback_data="main_menu")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

    async def start_bot(self):
        """Start the bot with proper async handling"""
        try:
            print("🌟 Starting Fast ZOE AI Life Coach Bot... 🌟")
            
            self.initialize_application()
            if not self.application:
                raise Exception("Failed to initialize application")
            
            print("🚀 Fast ZOE AI Bot is now online and ready!")
            print("🌟 All 7 specialized agents are active!")
            print("⚡ Optimized for lightning-fast responses!")
            
            # Initialize and start the application
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
            
            # Keep the bot running
            while True:
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            print("\n🛑 Shutting down Fast ZOE AI Bot...")
            if self.application:
                await self.application.stop()
                await self.application.shutdown()
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            print(f"❌ Error starting bot: {e}")

# Create global bot instance
fast_zoe_bot = FastZoeAI()

async def main():
    """Main function to run the bot"""
    await fast_zoe_bot.start_bot()

if __name__ == "__main__":
    asyncio.run(main())
