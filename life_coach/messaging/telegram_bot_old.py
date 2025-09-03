import asyncio
import logging
from life_coach.agents.coaching_workflow import process_user_message
from typing import Dict, Any, Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from life_coach.config.settings import settings
logger = logging.getLogger(__name__)

"""Telegram bot integration for Zoe AI Life Coach."""

class TelegramBotService:
	def __init__(self):
		self.application = None
		self.user_sessions: Dict[str, Dict[str, Any]] = {}
		self._initialize_application()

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
			self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
			self.application.add_handler(CallbackQueryHandler(self.handle_callback_query))
			logger.info("Telegram bot application initialized")
		except Exception as e:
			logger.error(f"Failed to initialize Telegram application: {e}")
			self.application = None

	async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		avatar_url = "https://i.imgur.com/0y0y0y0.png"  # Replace with Zoe's avatar image URL
		welcome_message = (
			f"<b>� Welcome to Zoe AI Life Coach! �</b>\n\n"
			f"👋 Hi {user.first_name}! <a href='{avatar_url}'>🖼️</a> I'm <b>Zoe AI</b>, your personal Life Coach.\n"
			"<i>Ready to level up your life? Let's go!</i>\n\n"
			"<b>✨ Choose an option or ask your own question ✨</b>\n"
			"<b>💬 Agents:</b>\n"
			"📝 Info Collection — Share your goals, motivation, and schedule!\n"
			"🔬 Deep Research — Get expert tips and research summaries!\n"
			"🗂️ Plan Creation — Receive a personalized plan!\n"
			"⏰ Reminders — Set reminders and get workout details!\n"
			"💡 Motivation — Daily inspiration and encouragement!\n"
			"📅 Weekly Calibration — Sunday check-in for next week!\n"
			"🔄 Plan Adjustment — Instantly tweak your plan!\n\n"
			"🚀 <b>Let's make you unstoppable!</b>\n\n"
			"<b>Quick Start:</b>\n"
			"• Set a Goal\n"
			"• Get Motivation\n"
			"• Plan My Week\n"
			"• Set a Reminder\n"
			"• <b>Adjust My Plan</b>\n"
			"<i>Type anything or tap an option below!</i>"
		)
		keyboard = [
			[InlineKeyboardButton("📝 Info", callback_data="info_collection"), InlineKeyboardButton("🔬 Research", callback_data="deep_research")],
			[InlineKeyboardButton("🗂️ Plan", callback_data="plan_creation"), InlineKeyboardButton("⏰ Reminders", callback_data="reminders")],
			[InlineKeyboardButton("💡 Motivation", callback_data="motivation"), InlineKeyboardButton("📅 Calibration", callback_data="weekly_calibration")],
			[InlineKeyboardButton("🔄 Adjust Plan", callback_data="plan_adjustment")],
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await update.message.reply_text(welcome_message, reply_markup=reply_markup, parse_mode="HTML")

	async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		help_text = (
			"🤖 Zoe AI Life Coach - Help Guide\n\n"
			"Commands:\n"
			"/start - Start your coaching journey\n"
			"/help - Show this help message\n\n"
			"How to use me:\n"
			"• Tell me about your goals: 'I want to learn Spanish'\n"
			"• Check your progress: 'How am I doing with my goals?'\n"
			"• Get motivation: 'I need some encouragement'\n"
			"• Set reminders: 'Remind me to exercise daily'\n\n"
			"I'll provide personalized coaching with real AI-powered responses!"
		)
		await update.message.reply_text(help_text)

	async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		message_text = update.message.text
		user_id = str(user.id)
		logger.info(f"Received message from user {user_id}: {message_text}")
		try:
			user_context = self.user_sessions.get(user_id, {})
			result = process_user_message(
				user_id=user_id,
				message=message_text,
				context=user_context
			)
			self.user_sessions[user_id] = {
				**user_context,
				"last_message": message_text,
				"last_response": result["response"],
				"intent": result["intent"]
			}
			await update.message.reply_text(result["response"])
			logger.info(f"Sent response to user {user_id}: {result['response'][:100]}...")
		except Exception as e:
			logger.error(f"Error processing message from user {user_id}: {str(e)}")
			error_message = (
				"I'm sorry, I encountered an error while processing your message. Please try again, or contact support if the problem persists."
			)
			await update.message.reply_text(error_message)

	async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		query = update.callback_query
		await query.answer()
		option = query.data
		responses = {
			"info_collection": "📝 <b>Info Collection Agent</b>\nLet's get to know you! What are your main goals, what motivates you, and what does your schedule look like? Share anything you'd like to achieve! 😊",
			"deep_research": "🔬 <b>Deep Research Agent</b>\nReady for expert advice? Tell me your challenge or area of interest, and I'll find the best methods and create a research summary just for you! 📚✨",
			"plan_creation": "🗂️ <b>Plan Creation Agent</b>\nLet's build your personalized plan! What would you like a plan for? I'll use your info and my research to craft something perfect for you. 📝✅",
			"reminders": "⏰ <b>Reminder Agent</b>\nNever miss a beat! What would you like to be reminded about, and when? I can also send you workout or exercise details to keep you on track. 💪⏳",
			"motivation": "💡 <b>Motivation Agent</b>\nNeed a boost? I'll send you morning and night motivation messages and remind you of your WHY. What inspires you most? 🌅🌙",
			"weekly_calibration": "📅 <b>Weekly Calibration Agent</b>\nLet's make every week better! Would you like to set a weekly check-in time so we can review and adjust your schedule together every Sunday? 🎉📆",
			"plan_adjustment": "🔄 <b>Plan Adjustment Agent</b>\nInstant tweaks for your plan! What would you like to change or improve in your current plan? Your feedback helps me make it perfect for you! 🛠️💡"
		}
		reply = responses.get(option, "<b>I'm Zoe AI, your advanced Life Coach.</b> How can I help you today?")
		await query.edit_message_text(reply, parse_mode="HTML")

	async def send_message(self, chat_id: str, message: str):
		if self.application:
			await self.application.bot.send_message(chat_id=chat_id, text=message)
			return True
		return False

	async def stop_bot(self):
		if self.application:
			await self.application.stop()
			logger.info("Telegram bot stopped")

	async def start_bot(self):
		if not self.application:
			raise ValueError("Telegram application not initialized")
		logger.info("Telegram bot initialized and ready to poll")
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


telegram_bot = TelegramBotService()

