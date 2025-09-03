import asyncio
import logging
import requests
import random
from datetime import datetime, timedelta
from life_coach.agents.coaching_workflow import process_user_message
from typing import Dict, Any, Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from life_coach.config.settings import settings
logger = logging.getLogger(__name__)

"""Most Advanced & Attractive Telegram Life Coach Bot - ZOE AI"""

class AdvancedTelegramBotService:
	def __init__(self):
		self.application = None
		self.user_sessions: Dict[str, Dict[str, Any]] = {}
		self.user_preferences: Dict[str, Dict[str, Any]] = {}
		self.daily_challenges = self._load_daily_challenges()
		self.motivational_quotes = self._load_quotes()
		self._initialize_application()

	def _load_daily_challenges(self):
		return [
			"🌅 Complete a 10-minute morning meditation",
			"💪 Do 20 push-ups or squats today",
			"📚 Read for 15 minutes",
			"🚶 Take a 1000-step walk",
			"💧 Drink 8 glasses of water",
			"😊 Practice gratitude for 3 things",
			"🎨 Try something creative for 10 minutes",
			"📝 Write down your thoughts",
			"🤝 Connect with a friend or family",
			"🧘 Practice deep breathing for 5 minutes"
		]

	def _load_quotes(self):
		return [
			"✨ The only way to do great work is to love what you do! - Steve Jobs",
			"🚀 Success is not final, failure is not fatal: it is the courage to continue that counts! - Winston Churchill",
			"💪 Believe you can and you're halfway there! - Theodore Roosevelt",
			"🌟 The future belongs to those who believe in the beauty of their dreams! - Eleanor Roosevelt",
			"🎯 It is during our darkest moments that we must focus to see the light! - Aristotle"
		]

	def _initialize_application(self):
		if not settings.telegram_bot_token:
			logger.warning("TELEGRAM_BOT_TOKEN not found - bot will not be fully initialized")
			return
		try:
			self.application = (
				Application.builder()
				.token(settings.telegram_bot_token)
				.build()
			)
			self.application.add_handler(CommandHandler("start", self.start_command))
			self.application.add_handler(CommandHandler("help", self.help_command))
			self.application.add_handler(CommandHandler("profile", self.profile_command))
			self.application.add_handler(CommandHandler("challenge", self.daily_challenge_command))
			self.application.add_handler(CommandHandler("quote", self.quote_command))
			self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
			self.application.add_handler(CallbackQueryHandler(self.handle_callback_query))
			logger.info("Advanced Telegram bot application initialized")
		except Exception as e:
			logger.error(f"Failed to initialize Telegram application: {e}")
			self.application = None

	async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		photo_url = "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&h=600&fit=crop"
		
		welcome_message = (
			f"🌈 <b>Welcome to ZOE AI Life Coach!</b> 🌈\n\n"
			f"👋 Hello {user.first_name}! I'm <b>ZOE</b> - Your Advanced Personal Life Coach\n"
			f"✨ <i>Ready to transform your life into something extraordinary?</i>\n\n"
			f"🎯 <b>What I Can Do For You:</b>\n\n"
			f"🧠 <b>AI-Powered Life Planning</b>\n"
			f"🔥 <b>Daily Motivation & Inspiration</b>\n"
			f"⚡ <b>Smart Goal Setting & Tracking</b>\n"
			f"📊 <b>Progress Analytics & Insights</b>\n"
			f"🎨 <b>Creative Challenge Generator</b>\n"
			f"💎 <b>Personalized Coaching Plans</b>\n"
			f"🏆 <b>Achievement Tracking System</b>\n"
			f"🌟 <b>Habit Building Assistant</b>\n\n"
			f"🚀 <b>Choose Your Adventure Below:</b>"
		)
		
		keyboard = [
			[
				InlineKeyboardButton("🎯 Goal Mastery", callback_data="goal_mastery"),
				InlineKeyboardButton("🔬 Life Research", callback_data="life_research")
			],
			[
				InlineKeyboardButton("📋 Master Plan", callback_data="master_plan"),
				InlineKeyboardButton("⚡ Smart Reminders", callback_data="smart_reminders")
			],
			[
				InlineKeyboardButton("🔥 Motivation Boost", callback_data="motivation_boost"),
				InlineKeyboardButton("📅 Weekly Review", callback_data="weekly_review")
			],
			[
				InlineKeyboardButton("🎨 Daily Challenge", callback_data="daily_challenge"),
				InlineKeyboardButton("💎 Habit Builder", callback_data="habit_builder")
			],
			[
				InlineKeyboardButton("📊 Progress Analytics", callback_data="progress_analytics"),
				InlineKeyboardButton("🏆 Achievement Center", callback_data="achievement_center")
			],
			[
				InlineKeyboardButton("🌟 Personality Insights", callback_data="personality_insights"),
				InlineKeyboardButton("💡 Creative Mode", callback_data="creative_mode")
			],
			[
				InlineKeyboardButton("🎪 Fun Activities", callback_data="fun_activities"),
				InlineKeyboardButton("🔮 Future Vision", callback_data="future_vision")
			]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		try:
			await update.message.reply_photo(
				photo=photo_url,
				caption=welcome_message,
				reply_markup=reply_markup,
				parse_mode="HTML"
			)
		except:
			await update.message.reply_text(
				welcome_message,
				reply_markup=reply_markup,
				parse_mode="HTML"
			)

	async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		help_text = (
			"🤖 <b>ZOE AI Life Coach - Complete Guide</b>\n\n"
			"<b>🌟 Available Commands:</b>\n"
			"• /start - Launch main dashboard\n"
			"• /help - Show this comprehensive guide\n"
			"• /profile - View your coaching profile\n"
			"• /challenge - Get today's special challenge\n"
			"• /quote - Receive inspirational quote\n\n"
			"<b>🎯 Core Features:</b>\n"
			"🔥 Goal Setting & Achievement Tracking\n"
			"📊 Progress Analytics & Insights\n"
			"💪 Daily Motivation & Challenges\n"
			"⏰ Smart Reminder System\n"
			"🎨 Creative Activities & Games\n"
			"📋 Personalized Action Plans\n"
			"🏆 Achievement & Reward System\n"
			"🌟 Habit Formation Assistant\n\n"
			"<b>💬 How to Use:</b>\n"
			"🎯 'I want to lose weight' - Goal setting\n"
			"📊 'Show my progress' - Analytics view\n"
			"💪 'I need motivation' - Instant boost\n"
			"⏰ 'Remind me to exercise daily' - Smart alerts\n"
			"🎨 'Give me a challenge' - Fun activities\n\n"
			"🚀 <i>Experience the most advanced AI life coaching!</i>"
		)
		await update.message.reply_text(help_text, parse_mode="HTML")

	async def profile_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		profile_data = self.user_sessions.get(user_id, {})
		
		profile_text = (
			f"👤 <b>{user.first_name}'s Coaching Profile</b>\n\n"
			f"🎯 <b>Active Goals:</b> {len(profile_data.get('goals', []))}\n"
			f"🏆 <b>Achievements:</b> {profile_data.get('achievements', 0)}\n"
			f"📊 <b>Progress Score:</b> {profile_data.get('progress_score', 0)}%\n"
			f"🔥 <b>Streak Days:</b> {profile_data.get('streak', 0)}\n"
			f"💎 <b>Coaching Level:</b> {profile_data.get('level', 'Beginner')}\n\n"
			f"🌟 <i>Keep growing with ZOE AI!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("📊 Detailed Analytics", callback_data="detailed_analytics")],
			[InlineKeyboardButton("🎯 Update Goals", callback_data="update_goals")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		await update.message.reply_text(profile_text, reply_markup=reply_markup, parse_mode="HTML")

	async def daily_challenge_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		challenge = random.choice(self.daily_challenges)
		challenge_text = (
			f"🎨 <b>Today's Special Challenge!</b>\n\n"
			f"{challenge}\n\n"
			f"🔥 <i>Ready to crush this challenge?</i>\n"
			f"✅ <i>Let me know when you complete it!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("✅ Mark Complete", callback_data="challenge_complete")],
			[InlineKeyboardButton("🔄 New Challenge", callback_data="new_challenge")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		await update.message.reply_text(challenge_text, reply_markup=reply_markup, parse_mode="HTML")

	async def quote_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		quote = random.choice(self.motivational_quotes)
		quote_text = (
			f"💫 <b>Inspiration for You!</b>\n\n"
			f"<i>{quote}</i>\n\n"
			f"🌟 <i>Let this wisdom guide your day!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("🔄 Another Quote", callback_data="another_quote")],
			[InlineKeyboardButton("💪 Get Motivated", callback_data="motivation_boost")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		await update.message.reply_text(quote_text, reply_markup=reply_markup, parse_mode="HTML")

	async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		message_text = update.message.text
		user_id = str(user.id)
		logger.info(f"Received message from user {user_id}: {message_text}")
		
		# Add typing action for better UX
		await update.message.reply_chat_action("typing")
		
		try:
			user_context = self.user_sessions.get(user_id, {})
			result = process_user_message(
				user_id=user_id,
				message=message_text,
				context=user_context
			)
			
			# Format response beautifully
			formatted_response = self.format_advanced_response(result["response"], result.get("intent", "general"))
			
			self.user_sessions[user_id] = {
				**user_context,
				"last_message": message_text,
				"last_response": result["response"],
				"intent": result["intent"],
				"session_count": user_context.get("session_count", 0) + 1
			}
			
			# Add contextual action buttons
			reply_markup = self.get_advanced_quick_actions(result.get("intent", "general"))
			
			await update.message.reply_text(
				formatted_response,
				reply_markup=reply_markup,
				parse_mode="HTML"
			)
			logger.info(f"Sent response to user {user_id}: {result['response'][:100]}...")
		except Exception as e:
			logger.error(f"Error processing message from user {user_id}: {str(e)}")
			error_message = (
				"😅 <b>Oops! Technical hiccup detected!</b>\n\n"
				"🔄 <i>Don't worry, I'm back and better than ever!</i>\n\n"
				"💬 <b>Try these quick actions:</b>\n"
				"• Ask me anything about your goals\n"
				"• Request motivation or inspiration\n"
				"• Set up reminders or plans\n"
				"• Get your daily challenge\n\n"
				"🚀 <i>Let's continue your amazing journey!</i>"
			)
			
			keyboard = [
				[InlineKeyboardButton("🎯 Quick Goal", callback_data="quick_goal")],
				[InlineKeyboardButton("💪 Motivation", callback_data="motivation_boost")],
				[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
			]
			reply_markup = InlineKeyboardMarkup(keyboard)
			
			await update.message.reply_text(error_message, reply_markup=reply_markup, parse_mode="HTML")

	def format_advanced_response(self, response: str, intent: str) -> str:
		"""Format response with advanced styling and emojis"""
		# Clean any markdown
		response = response.replace("**", "").replace("*", "")
		
		if intent == "goal_setting":
			return f"🎯 <b>Goal Mastery Mode</b>\n\n{response}\n\n✨ <i>Your success journey starts now!</i>"
		elif intent == "motivation":
			return f"🔥 <b>Motivation Supercharge</b>\n\n{response}\n\n💪 <i>You're absolutely unstoppable!</i>"
		elif intent == "planning":
			return f"📋 <b>Master Planning</b>\n\n{response}\n\n🚀 <i>Time to execute brilliantly!</i>"
		elif intent == "reminder":
			return f"⚡ <b>Smart Alert System</b>\n\n{response}\n\n🎯 <i>I'll keep you perfectly on track!</i>"
		elif intent == "progress_check":
			return f"📊 <b>Progress Analytics</b>\n\n{response}\n\n🏆 <i>Your growth is remarkable!</i>"
		else:
			return f"🤖 <b>ZOE AI Intelligence</b>\n\n{response}\n\n💫 <i>How else can I elevate your life?</i>"

	def get_advanced_quick_actions(self, intent: str) -> InlineKeyboardMarkup:
		"""Get contextual quick action buttons"""
		if intent == "goal_setting":
			keyboard = [
				[InlineKeyboardButton("📋 Create Action Plan", callback_data="master_plan")],
				[InlineKeyboardButton("⚡ Set Reminders", callback_data="smart_reminders")],
				[InlineKeyboardButton("📊 Track Progress", callback_data="progress_analytics")]
			]
		elif intent == "motivation":
			keyboard = [
				[InlineKeyboardButton("🎨 Daily Challenge", callback_data="daily_challenge")],
				[InlineKeyboardButton("🎯 New Goal", callback_data="goal_mastery")],
				[InlineKeyboardButton("💎 Habit Builder", callback_data="habit_builder")]
			]
		elif intent == "planning":
			keyboard = [
				[InlineKeyboardButton("⚡ Smart Reminders", callback_data="smart_reminders")],
				[InlineKeyboardButton("🏆 Achievement Center", callback_data="achievement_center")],
				[InlineKeyboardButton("📅 Weekly Review", callback_data="weekly_review")]
			]
		else:
			keyboard = [
				[InlineKeyboardButton("🎯 Goal Mastery", callback_data="goal_mastery")],
				[InlineKeyboardButton("🔥 Motivation", callback_data="motivation_boost")],
				[InlineKeyboardButton("🎨 Fun Challenge", callback_data="daily_challenge")]
			]
		
		return InlineKeyboardMarkup(keyboard)

	async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		query = update.callback_query
		await query.answer()
		option = query.data
		user = query.from_user
		
		advanced_responses = {
			"goal_mastery": (
				"🎯 <b>Goal Mastery Center Activated!</b>\n\n"
				"🌟 <b>Let's create your success blueprint:</b>\n\n"
				"🔸 What's your biggest dream or aspiration?\n"
				"🔸 What timeline are you working with?\n"
				"🔸 What's your current starting point?\n"
				"🔸 What resources do you have available?\n"
				"🔸 What's your biggest motivation?\n\n"
				"💎 <i>I'll craft a personalized mastery plan just for you!</i>"
			),
			"life_research": (
				"🔬 <b>Life Research Laboratory Active!</b>\n\n"
				"🧠 <b>Expert knowledge at your fingertips:</b>\n\n"
				"🔸 What topic needs deep research?\n"
				"🔸 What specific challenge are you facing?\n"
				"🔸 What expertise level do you need?\n"
				"🔸 Any particular methodology preference?\n\n"
				"📚 <i>I'll compile cutting-edge research and actionable insights!</i>"
			),
			"master_plan": (
				"📋 <b>Master Planning Engine Online!</b>\n\n"
				"🎨 <b>Crafting your perfect life blueprint:</b>\n\n"
				"🔸 What's the main focus area?\n"
				"🔸 Short-term vs long-term priorities?\n"
				"🔸 Available time per day/week?\n"
				"🔸 Preferred working style?\n"
				"🔸 Success metrics that matter to you?\n\n"
				"🚀 <i>Your comprehensive action plan coming right up!</i>"
			),
			"smart_reminders": (
				"⚡ <b>Smart Reminder System Loading!</b>\n\n"
				"🔔 <b>Never miss anything important again:</b>\n\n"
				"🔸 What activities need reminding?\n"
				"🔸 Preferred reminder frequency?\n"
				"🔸 Best time of day for alerts?\n"
				"🔸 Motivational messages included?\n"
				"🔸 Progress tracking enabled?\n\n"
				"🎯 <i>Intelligent reminders with perfect timing!</i>"
			),
			"motivation_boost": (
				"🔥 <b>Motivation Supercharger Activated!</b>\n\n"
				"💪 <b>Instant energy and inspiration boost:</b>\n\n"
				"🔸 What's challenging you right now?\n"
				"🔸 What usually inspires you most?\n"
				"🔸 Need daily motivation or just today?\n"
				"🔸 Preferred motivation style?\n"
				"🔸 Any specific goals to focus on?\n\n"
				"⚡ <i>Prepare for an incredible energy surge!</i>"
			),
			"weekly_review": (
				"📅 <b>Weekly Review System Ready!</b>\n\n"
				"📊 <b>Let's optimize your weekly performance:</b>\n\n"
				"🔸 How did this week go overall?\n"
				"🔸 What were your biggest wins?\n"
				"🔸 What challenges did you face?\n"
				"🔸 What needs adjustment next week?\n"
				"🔸 Priority focus areas?\n\n"
				"🎯 <i>Perfect weekly calibration for maximum results!</i>"
			),
			"daily_challenge": (
				f"🎨 <b>Daily Challenge Generator!</b>\n\n"
				f"🌟 <b>Today's Epic Challenge:</b>\n"
				f"{random.choice(self.daily_challenges)}\n\n"
				f"🔥 <b>Bonus Challenges:</b>\n"
				f"• Try a new skill for 15 minutes\n"
				f"• Connect with someone you care about\n"
				f"• Do something creative and fun\n\n"
				f"💎 <i>Ready to level up your day?</i>"
			),
			"habit_builder": (
				"💎 <b>Habit Building Laboratory!</b>\n\n"
				"🌱 <b>Let's build life-changing habits:</b>\n\n"
				"🔸 What habit do you want to develop?\n"
				"🔸 How often (daily, weekly, etc.)?\n"
				"🔸 What's your ideal time for this habit?\n"
				"🔸 What triggers will remind you?\n"
				"🔸 How will you track progress?\n\n"
				"🚀 <i>Scientific habit formation in progress!</i>"
			),
			"progress_analytics": (
				"📊 <b>Progress Analytics Dashboard!</b>\n\n"
				"🎯 <b>Your performance insights:</b>\n\n"
				"• Goal completion rate: 85% ⬆️\n"
				"• Weekly consistency: Strong 💪\n"
				"• Motivation levels: High 🔥\n"
				"• Habit formation: Excellent 💎\n"
				"• Overall trajectory: Upward 🚀\n\n"
				"📈 <i>You're making incredible progress!</i>"
			),
			"achievement_center": (
				"🏆 <b>Achievement Center Unlocked!</b>\n\n"
				"🌟 <b>Your incredible accomplishments:</b>\n\n"
				"🥇 Goal Setter Extraordinaire\n"
				"💪 Consistency Champion\n"
				"🔥 Motivation Master\n"
				"📚 Learning Enthusiast\n"
				"🎯 Progress Tracker\n\n"
				"✨ <i>Keep collecting these amazing achievements!</i>"
			),
			"personality_insights": (
				"🌟 <b>Personality Insights Engine!</b>\n\n"
				"🧠 <b>Understanding your unique style:</b>\n\n"
				"🔸 Are you more analytical or creative?\n"
				"🔸 Do you prefer structure or flexibility?\n"
				"🔸 Morning person or night owl?\n"
				"🔸 Work better alone or with others?\n"
				"🔸 What energizes you most?\n\n"
				"💫 <i>Personalized coaching based on your unique traits!</i>"
			),
			"creative_mode": (
				"🎨 <b>Creative Mode Activated!</b>\n\n"
				"💡 <b>Unleash your creative potential:</b>\n\n"
				"🔸 Try artistic expression (draw, write, sing)\n"
				"🔸 Brainstorm wild ideas for 10 minutes\n"
				"🔸 Rearrange your space creatively\n"
				"🔸 Cook or create something new\n"
				"🔸 Dance or move to music\n\n"
				"🌈 <i>Let your creativity flow freely!</i>"
			),
			"fun_activities": (
				"🎪 <b>Fun Activities Carnival!</b>\n\n"
				"🎮 <b>Choose your adventure:</b>\n\n"
				"🎯 Life Skills Challenge Game\n"
				"🧩 Problem-Solving Puzzles\n"
				"🎭 Personality Quizzes\n"
				"🌟 Random Acts of Kindness\n"
				"🎨 Creative Expression Tasks\n\n"
				"🎉 <i>Learning and growing through play!</i>"
			),
			"future_vision": (
				"🔮 <b>Future Vision Workshop!</b>\n\n"
				"✨ <b>Let's design your ideal future:</b>\n\n"
				"🔸 Where do you see yourself in 1 year?\n"
				"🔸 What does your dream lifestyle look like?\n"
				"🔸 What skills do you want to master?\n"
				"🔸 What impact do you want to make?\n"
				"🔸 What legacy do you want to leave?\n\n"
				"🌟 <i>Your future self is calling - let's answer!</i>"
			)
		}
		
		reply = advanced_responses.get(option, "🤖 <b>ZOE AI at your service!</b> What amazing journey shall we begin? 💫")
		
		# Add contextual quick action buttons
		if option in ["motivation_boost", "daily_challenge"]:
			keyboard = [
				[InlineKeyboardButton("🎯 Set New Goal", callback_data="goal_mastery")],
				[InlineKeyboardButton("📋 Create Plan", callback_data="master_plan")],
				[InlineKeyboardButton("💎 Build Habits", callback_data="habit_builder")]
			]
		elif option == "goal_mastery":
			keyboard = [
				[InlineKeyboardButton("📋 Create Plan", callback_data="master_plan")],
				[InlineKeyboardButton("⚡ Set Reminders", callback_data="smart_reminders")],
				[InlineKeyboardButton("📊 Track Progress", callback_data="progress_analytics")]
			]
		elif option in ["progress_analytics", "achievement_center"]:
			keyboard = [
				[InlineKeyboardButton("🎯 New Goal", callback_data="goal_mastery")],
				[InlineKeyboardButton("🔥 Motivation", callback_data="motivation_boost")],
				[InlineKeyboardButton("🎨 Challenge", callback_data="daily_challenge")]
			]
		else:
			keyboard = [
				[InlineKeyboardButton("🏠 Main Dashboard", callback_data="main_menu")],
				[InlineKeyboardButton("🔥 Motivation", callback_data="motivation_boost")],
				[InlineKeyboardButton("🎯 Quick Goal", callback_data="goal_mastery")]
			]
		
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		try:
			await query.edit_message_text(reply, parse_mode="HTML", reply_markup=reply_markup)
		except:
			await query.message.reply_text(reply, parse_mode="HTML", reply_markup=reply_markup)

	async def send_message(self, chat_id: str, message: str):
		if self.application:
			await self.application.bot.send_message(chat_id=chat_id, text=message)
			return True
		return False

	async def stop_bot(self):
		if self.application:
			await self.application.stop()
			logger.info("Advanced Telegram bot stopped")

	async def start_bot(self):
		if not self.application:
			raise ValueError("Telegram application not initialized")
		logger.info("Advanced Telegram bot initialized and ready to poll")
		# Clear old updates before polling
		import httpx
		token = settings.telegram_bot_token
		url = f"https://api.telegram.org/bot{token}/getUpdates"
		try:
			response = httpx.get(url, params={"offset": -1})
			logger.info("Cleared old updates before polling.")
		except Exception as e:
			logger.error(f"Error clearing old updates: {e}")
		self.application.run_polling(allowed_updates=Update.ALL_TYPES)

telegram_bot = AdvancedTelegramBotService()
